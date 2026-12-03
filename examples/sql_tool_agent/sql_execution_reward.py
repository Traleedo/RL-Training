"""sql_execution_reward：执行匹配奖励 —— gold SQL 与模型 SQL 在同一份
种子库上各跑一遍，比对结果集（Spider 官方指标的做法）。

为什么是执行匹配而不是字符串 EM
--------------------------------
SQL 的大小写、别名、子查询写法千差万别，字符串比对会把大量正确答案
误判为错。执行匹配只问一件事：**结果对不对**。模型和 gold 都在 scorer
本地用 sqlite3 从同一份种子重建 :memory: 库执行 —— 与沙箱里的世界完全
同源（数据准备时已保证 gold 在采样库上非空），无需访问沙箱。

奖励设计（v1 outcome-only）
--------------------------
- 结果集匹配（列名 + 多重集合的行，顺序无关）→ accuracy 1.0
- 其余（没发 SQL / SQL 报错 / 结果不一致）→ 0
- ``valid_weight``（默认 0）：模型 SQL 至少能执行时的格式分。默认关闭，
  和 GSM8K 的经验一致 —— 先让奖励只反映结果，避免中间态奖励被钻空子。

防 reward hacking 的两道闸
--------------------------
1. gold 结果必须非空（数据准备已滤过一次，这里再验一次）：空集匹配
   是执行匹配奖励最大的失效模式（``SELECT 1 LIMIT 1`` 碰巧同错）。
2. 列名必须匹配：只比行值的话，``SELECT *`` 与窄查询可能碰巧同值。

用法（examples/sql_tool_agent/sql_agent.yaml，配置就在本目录）::

    reward:
      scorer:
        type: sql_execution_reward
        seed_root: examples/sql_tool_agent   # seed_file 相对这个目录解析
      processors:
        - type: group_normalize

batch 契约：``F.SOLUTIONS``（gold SQL）+ ``seed_file``（种子引用，由
tool_agent 引擎从 prompt 记录逐行透传）；测试可直接传内联 ``seed`` 字段。
"""

from __future__ import annotations

import logging
import re
import sqlite3
import time
from pathlib import Path

import torch

from core import interfaces as F
from core.base_scorer import Scorer
from core.batch import Batch
from core.registry import register

__all__ = ["SqlExecutionReward", "extract_last_sql", "execute_script_last_select"]

logger = logging.getLogger(__name__)

#: 模型侧 SQL 提取：最后一个 ```sql / ```sqlite / 裸围栏。与
#: FencedCodeParser(code_tool="sql_exec") 的围栏口径一致。
_SQL_FENCE = re.compile(
    r"```[ \t]*(?:sql|sqlite)?[ \t]*\r?\n(?P<body>.*?)```",
    re.DOTALL | re.IGNORECASE,
)

_MAX_RESULT_ROWS = 100          # 比对用的行数上限（防巨型结果刷 CPU）


def extract_last_sql(text: str) -> str | None:
    """从响应文本里取最后一个 SQL 围栏的内容；没有围栏返回 None。"""
    if not text:
        return None
    matches = list(_SQL_FENCE.finditer(text))
    if not matches:
        return None
    body = matches[-1].group("body").strip()
    return body or None


def execute_script_last_select(
    conn: sqlite3.Connection, script: str, *, deadline: float | None = None
) -> tuple[list[str], list[tuple]] | None:
    """在连接上执行多语句脚本，返回最后一个 SELECT 的 (列名, 行)。

    - 语句切分用 ``sqlite3.complete_statement``（与沙箱 wrapper 同一算法，
      能处理字符串字面量里的分号）；
    - ``deadline`` 到点后通过 progress handler 中断（防递归 CTE 之类
      的长查询把评分挂死），返回 None。
    - 任何 SQL 错误都抛 ``sqlite3.Error`` —— 调用方决定怎么归因。
    """
    if deadline is not None:
        def _check() -> int:
            return 1 if time.monotonic() > deadline else 0

        conn.set_progress_handler(_check, 10_000)
    buf = ""
    last = None
    for ch in script:
        buf += ch
        if ch == ";" and sqlite3.complete_statement(buf):
            if buf.strip().rstrip(";").strip():
                cur = conn.execute(buf)
                if cur.description is not None:
                    last = (
                        [d[0] for d in cur.description],
                        cur.fetchall(),
                    )
            buf = ""
    if buf.strip():
        cur = conn.execute(buf)
        if cur.description is not None:
            last = ([d[0] for d in cur.description], cur.fetchall())
    return last


def _norm_value(v) -> str:
    """单元格归一：NULL / 数值（浮点按 %.10g 吸收舍入差）/ 字符串去首尾。"""
    if v is None:
        return "NULL"
    if isinstance(v, bool):
        return str(int(v))
    if isinstance(v, float):
        return f"{v:.10g}"
    return str(v).strip()


def _result_signature(
    cols: list[str], rows: list[tuple]
) -> tuple[tuple[str, ...], tuple[tuple[str, ...], ...]]:
    """列名（小写）+ 行的多重集合签名（排序，顺序无关）。"""
    norm_rows = sorted(
        tuple(_norm_value(v) for v in row) for row in rows[:_MAX_RESULT_ROWS]
    )
    return (tuple(c.lower() for c in cols), tuple(norm_rows))


@register("scorer", "sql_execution_reward")
class SqlExecutionReward(Scorer):
    requires = frozenset({F.RESPONSE_TEXTS, F.RESPONSE_MASK, F.SOLUTIONS})

    def __init__(
        self,
        seed_root: str = "examples/sql_tool_agent",
        exec_timeout_s: float = 10.0,
        accuracy_weight: float = 1.0,
        valid_weight: float = 0.0,
    ) -> None:
        super().__init__()
        self.seed_root = Path(seed_root)
        self.exec_timeout_s = float(exec_timeout_s)
        self.accuracy_weight = float(accuracy_weight)
        self.valid_weight = float(valid_weight)
        if self.accuracy_weight < 0 or self.valid_weight < 0:
            raise ValueError("权重必须 >= 0")
        if self.accuracy_weight + self.valid_weight == 0:
            raise ValueError("权重不能全为 0，否则奖励恒为 0、训练毫无信号")
        self._seed_cache: dict[str, str] = {}
        self._last_metrics: dict[str, float] = {}

    # ------------------------------------------------------------------
    # 种子 / 执行
    # ------------------------------------------------------------------
    def _seed_for(self, seed_file: str | None, seed_inline: str | None) -> str:
        if seed_inline:
            return seed_inline
        if not seed_file:
            raise ValueError("batch 缺少 seed_file（或内联 seed），无法重建数据库")
        if seed_file not in self._seed_cache:
            path = self.seed_root / seed_file
            self._seed_cache[seed_file] = path.read_text(encoding="utf-8")
        return self._seed_cache[seed_file]

    def _run_on_seed(
        self, seed: str, script: str
    ) -> tuple[list[str], list[tuple]] | None:
        """种子重建 :memory: 库 + 执行脚本；SQL 错误抛 sqlite3.Error。"""
        conn = sqlite3.connect(":memory:")
        try:
            conn.executescript(seed)
            return execute_script_last_select(
                conn, script, deadline=time.monotonic() + self.exec_timeout_s
            )
        finally:
            conn.close()

    # ------------------------------------------------------------------
    # 主流程
    # ------------------------------------------------------------------
    def score(self, batch: Batch) -> Batch:
        batch.require(
            F.RESPONSE_TEXTS, F.RESPONSE_MASK, F.SOLUTIONS,
            who=type(self).__name__,
        )
        texts = [str(t) for t in batch[F.RESPONSE_TEXTS]]
        solutions = [str(s) for s in batch[F.SOLUTIONS]]
        if len(solutions) != len(texts):
            raise ValueError(
                f"{F.SOLUTIONS} 的长度 {len(solutions)} 与 "
                f"{F.RESPONSE_TEXTS} 的长度 {len(texts)} 不一致"
            )
        seed_files = (
            [str(x) for x in batch["seed_file"]]
            if "seed_file" in batch else [None] * len(texts)
        )
        seeds_inline = (
            [str(x) for x in batch["seed"]]
            if "seed" in batch else [None] * len(texts)
        )
        if len(seed_files) != len(texts):
            raise ValueError(
                f"seed_file 的长度 {len(seed_files)} 与 batch 行数 {len(texts)} 不一致"
            )

        device = (
            batch[F.INPUT_IDS].device
            if F.INPUT_IDS in batch.tensors
            else torch.device("cpu")
        )

        gold_cache: dict[tuple[str, str], tuple | None] = {}
        rewards: list[float] = []
        n_match = n_valid = n_no_sql = n_sql_err = n_gold_fail = n_mismatch = 0

        for text, solution, seed_file, seed_inline in zip(
            texts, solutions, seed_files, seeds_inline
        ):
            # --- gold：按 (种子, gold) 缓存（同一组 n 条采样完全相同）---
            # 种子取不到是数据准备事故：直接炸（fail fast），不要静默零分。
            seed = self._seed_for(seed_file, seed_inline)
            cache_key = (seed_file or "", solution)
            if cache_key not in gold_cache:
                try:
                    gold = self._run_on_seed(seed, solution)
                    gold_cache[cache_key] = (
                        gold if gold and gold[1] else None   # 空 gold 视为坏题
                    )
                except sqlite3.Error:
                    gold_cache[cache_key] = None
            gold = gold_cache[cache_key]
            if gold is None:
                n_gold_fail += 1
                rewards.append(0.0)
                continue

            # --- 模型侧 ---
            sql = extract_last_sql(text)
            if sql is None:
                n_no_sql += 1
                rewards.append(0.0)
                continue
            try:
                got = self._run_on_seed(seed, sql)
            except sqlite3.Error:
                n_sql_err += 1
                rewards.append(0.0)
                continue
            valid = got is not None
            if valid:
                n_valid += 1
            if (
                valid
                and _result_signature(got[0], got[1])
                == _result_signature(gold[0], gold[1])
            ):
                n_match += 1
                rewards.append(self.accuracy_weight + self.valid_weight)
            elif valid:
                n_mismatch += 1
                rewards.append(self.valid_weight)
            else:
                rewards.append(0.0)

        batch[F.REWARDS] = torch.tensor(rewards, dtype=torch.float32, device=device)
        n = max(len(texts), 1)
        self._last_metrics = {
            "reward/accuracy": n_match / n,
            "reward/sql_valid": n_valid / n,
            "reward/no_sql": n_no_sql / n,
            "reward/sql_error": n_sql_err / n,
            "reward/result_mismatch": n_mismatch / n,
            "reward/gold_fail": n_gold_fail / n,
        }
        if n_gold_fail:
            logger.warning(
                "%d/%d 条 gold 在种子库上执行失败或结果为空（按 0 处理）。"
                "这通常是数据准备问题，先查 prepare_spider 的丢弃统计。",
                n_gold_fail, len(texts),
            )
        return batch

    def metrics(self) -> dict[str, float]:
        return dict(self._last_metrics)
