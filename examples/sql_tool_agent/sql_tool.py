"""sql_exec 工具：模型输出 SQL → 沙箱内存重建数据库 → 执行 → 结果回给模型。

设计要点（详见与本项目 tool_agent 架构的讨论）
------------------------------------------------
1. **不新增沙箱协议**：SQL 作为参数嵌进一段 Python wrapper，走现有的
   ``SandboxClient.run_code``（/run_code 协议）。sqlite3 是 Python 标准库，
   沙箱侧零安装 —— 一台 python executor 服务全部工具共用。
2. **用完即毁的内存库**：每次 ``execute`` 都是「``:memory:`` 建库 → 灌种子
   数据 → 执行模型 SQL」一气呵成。跨调用不持久，所以天然幂等（重试安全）、
   无历史污染、scorer 的 gold 比对干净。多步探索靠**单次调用内的多语句**
   支持：模型可以发 ``CREATE TEMP TABLE ...; SELECT ...;`` 脚本，
   只回传最后一个 SELECT 的结果。
3. **种子数据由 prompt 侧携带**：数据准备阶段用 ``seed_utils.sqlite_to_seed``
   把 Spider 的 .sqlite 库 dump 成种子文本，放进训练记录的 ``seed`` 字段；
   ``ToolAgentRolloutEngine`` 在 ``create(task=record)`` 时透传给本工具。
4. **错误是训练信号**：SQL 写错（语法/列名不存在）→ wrapper 捕获 →
   stderr 带一句可归因的 ``SQL error: ...`` → 回给模型自我修正。
   只有沙箱本身不可用才是 INFRA（该轨迹丢弃，不进 reward）。

用法（配置形态，``examples/sql_tool_agent/sql_agent.yaml``）::

    rollout:
      type: tool_agent
      code_tool: sql_exec          # FencedCodeParser 按这个名字提取围栏代码
      tools:
        - type: sql_exec
          sandbox_url: http://127.0.0.1:8080
          max_rows: 20
          run_timeout: 10

奖励约定：outcome-only —— ``ToolResult.reward`` 恒 0.0，最终奖励由
scorer（``sql_execution_reward``，待写）用 ``last_sql(instance_id)``
或轨迹文本里最后的 SQL 与 gold 比对。``calc_reward`` 不覆写。
"""

from __future__ import annotations

import asyncio
import logging
from pathlib import Path

from core.base_tool import (
    BaseTool,
    OpenAIFunctionParametersSchema,
    OpenAIFunctionPropertySchema,
    OpenAIFunctionSchema,
    OpenAIFunctionToolSchema,
    ToolResult,
    ToolStatus,
)
from core.registry import register
from core.sandbox_client import SandboxClient

logger = logging.getLogger(__name__)

__all__ = ["SqlTool", "build_sql_wrapper", "last_result_rows"]

#: wrapper 模板。种子与脚本都以 repr() 字面量嵌入，引号/换行/分号安全。
#: 种子走 gzip+base64：SQL INSERT 文本压缩率 11~20%，可以把大库塞进
#: 沙箱的 code 长度限制（mini_sandbox 默认 20000 字符）。
#: 多语句按「逐字符累积 + ``sqlite3.complete_statement`` 在分号处判定」
#: 切分 —— stdlib 官方认可的判定，能处理字符串字面量里的分号；逐字符是
#: 因为模型会把多条语句挤在同一行，按行累积会一次吃到两条。
_TEMPLATE = '''\
import base64, gzip, sqlite3, sys

try:
    seed = gzip.decompress(base64.b64decode({seed})).decode("utf-8")
    conn = sqlite3.connect(":memory:")
    conn.executescript(seed)
    buf = ""
    last = None
    for ch in {script}:
        buf += ch
        if ch == ";" and sqlite3.complete_statement(buf):
            if buf.strip().rstrip(";").strip():
                cur = conn.execute(buf)
                if cur.description is not None:
                    last = ([d[0] for d in cur.description],
                            cur.fetchmany({max_rows}))
            buf = ""
    if buf.strip():
        cur = conn.execute(buf)
        if cur.description is not None:
            last = ([d[0] for d in cur.description],
                    cur.fetchmany({max_rows}))
except Exception as exc:
    print(f"SQL error: {{exc}}", file=sys.stderr)
    sys.exit(1)

if last is None:
    print("NO_RESULT: no SELECT in script")
else:
    cols, rows = last
    print("\\t".join(cols))
    for row in rows:
        print("\\t".join("NULL" if v is None else str(v) for v in row))
    suffix = " (truncated at {max_rows})" if len(rows) == {max_rows} else ""
    print("[%d rows]%s" % (len(rows), suffix))
'''


def build_sql_wrapper(seed_sql: str, script_sql: str, *, max_rows: int = 20) -> str:
    """组装一次 ``/run_code`` 请求体：内存建库 + 执行脚本 + 打印结果。

    模型 SQL 里的任何异常都被捕获并以 ``SQL error: ...`` 形式写 stderr、
    以非零码退出 —— 归因给模型，而不是沙箱故障。
    """
    import base64
    import gzip

    payload = base64.b64encode(
        gzip.compress(seed_sql.encode("utf-8"), 9)
    ).decode("ascii")
    return _TEMPLATE.format(
        seed=repr(payload),
        script=repr(script_sql),
        max_rows=int(max_rows),
    )


def last_result_rows(stdout: str) -> int:
    """从 wrapper 的 stdout 里解析行数标注（metrics 用，解析失败返回 -1）。"""
    import re

    match = re.search(r"\[(\d+) rows", stdout)
    return int(match.group(1)) if match else -1


@register("tool", "sql_exec")
class SqlTool(BaseTool):
    """在共享沙箱里执行模型 SQL。每个实例一份种子，实例间互不可见。"""

    def __init__(self, config: dict | None = None, **kwargs):
        # 与 python_exec 相同的双构造方式：registry 走 cls(**cfg)，测试可传 dict
        cfg = {**(config or {}), **kwargs}
        self._timeout = int(cfg.get("run_timeout", 10))
        self._max_rows = int(cfg.get("max_rows", 20))
        self._seed_root = Path(cfg.get("seed_root", "."))
        injected = cfg.get("sandbox")          # 测试注入的假沙箱
        if injected is not None:
            self._client = injected
        else:
            if "sandbox_url" not in cfg:
                raise KeyError(
                    "sql_exec 需要 sandbox_url（或 rollout.sandbox_url 兜底，"
                    "或测试注入 sandbox=）。收到的键："
                    f"{sorted(cfg)}"
                )
            self._client = SandboxClient(
                cfg["sandbox_url"],
                run_timeout=self._timeout,
                token=cfg.get("token") or None,
                max_retries=int(cfg.get("max_retries", 2)),
                backoff_base=float(cfg.get("backoff_base", 0.3)),
                max_concurrency=int(cfg.get("max_concurrency", 32)),
                max_output_chars=int(cfg.get("max_output_chars", 4000)),
            )
        super().__init__(
            "sql_exec",
            description="Run SQLite statements against the task database",
        )
        self._seeds: dict[str, str] = {}
        self._last_sql: dict[str, str] = {}
        self._opened = False
        self._open_lock = asyncio.Lock()

    # ------------------------------------------------------------------
    # 生命周期
    # ------------------------------------------------------------------
    async def _ensure_open(self) -> None:
        async with self._open_lock:
            if not self._opened:
                await self._client.open()
                self._opened = True

    async def close(self) -> None:
        async with self._open_lock:
            if self._opened:
                await self._client.close()
                self._opened = False

    async def create(self, instance_id: str, **kwargs) -> None:
        """登记这条轨迹的建库种子。

        种子两种给法（task 记录二选一，内联优先）：

        - ``seed``：内联建库 SQL 文本（小环境 / 单测用）
        - ``seed_file``：相对 ``seed_root`` 的种子文件路径（Spider 这类
          多题共库的数据集用——种子按库只存一份，训练记录只带路径）

        缺种子是**数据准备错误**（不是模型错误）：raise 让引擎按 INFRA
        丢弃整条轨迹，训练 200 步后才发现奖励全零是最贵的失败方式。
        """
        task = kwargs.get("task")
        seed = task.get("seed") if isinstance(task, dict) else None
        if not seed or not str(seed).strip():
            seed_file = task.get("seed_file") if isinstance(task, dict) else None
            if seed_file:
                path = self._seed_root / str(seed_file)
                try:
                    seed = path.read_text(encoding="utf-8")
                except OSError as exc:
                    raise ValueError(
                        f"轨迹 {instance_id} 的 seed_file 读不到：{path}（{exc}）。"
                        f"检查 seed_root 配置与数据准备产物是否齐全。"
                    ) from exc
        if not seed or not str(seed).strip():
            raise ValueError(
                f"轨迹 {instance_id} 缺少 seed：task 里既没有有效的 'seed' "
                f"字段也没有可读的 'seed_file'（数据准备脚本负责提供其一）。"
            )
        self._seeds[instance_id] = str(seed)

    async def release(self, instance_id: str, **kwargs) -> None:
        self._seeds.pop(instance_id, None)
        self._last_sql.pop(instance_id, None)

    # ------------------------------------------------------------------
    # 执行
    # ------------------------------------------------------------------
    def get_openai_schema(self) -> OpenAIFunctionToolSchema:
        return OpenAIFunctionToolSchema(
            type="function",
            function=OpenAIFunctionSchema(
                name="sql_exec",
                description=(
                    "Run one or more SQLite statements against the task "
                    "database and return the result table of the LAST "
                    "SELECT. Every call starts from the ORIGINAL database: "
                    "writes (CREATE/INSERT/UPDATE) do NOT persist across "
                    "calls, so do intermediate work with temp tables inside "
                    "a single call. Avoid SELECT * on large tables."
                ),
                parameters=OpenAIFunctionParametersSchema(
                    type="object",
                    properties={
                        "sql": OpenAIFunctionPropertySchema(
                            type="string",
                            description="SQLite statements, separated by ';'.",
                        ),
                    },
                    required=["sql"],
                ),
            ),
        )

    async def execute(self, instance_id: str, parameters: dict, **kwargs) -> ToolResult:
        sql = parameters.get("sql")
        if not isinstance(sql, str) or not sql.strip():
            return ToolResult(
                text="Error: missing or invalid required parameter 'sql' (string)",
                status=ToolStatus.BAD_PARAMS,
                metrics={"bad_params": 1},
            )

        seed = self._seeds.get(instance_id)
        if seed is None:
            # create 没跑过 / 已 release：轨迹级状态错误 → INFRA，不归因模型
            return ToolResult(
                text="",
                status=ToolStatus.INFRA,
                metrics={"missing_seed": 1},
            )

        await self._ensure_open()
        run = await self._client.run_code(
            build_sql_wrapper(seed, sql, max_rows=self._max_rows)
        )

        if not run.usable:
            return ToolResult(text="", status=ToolStatus.INFRA, metrics=run.metrics)
        if run.status is ToolStatus.TIMEOUT:
            return ToolResult(
                text=f"Error: query timed out after {self._timeout}s "
                     f"(check for expensive scans or missing LIMIT)",
                status=ToolStatus.OK,
                metrics={"timed_out": 1.0, "sql_chars": float(len(sql))},
            )

        if run.return_code == 0:
            # 成功执行：记住这条 SQL 供 scorer 取用（同实例覆盖，留下最后一次）
            self._last_sql[instance_id] = sql
            return ToolResult(
                text=run.stdout.rstrip() or "(empty result)",
                status=ToolStatus.OK,
                metrics={
                    "result_rows": float(last_result_rows(run.stdout)),
                    "sql_chars": float(len(sql)),
                    **run.metrics,
                },
            )

        # SQL 写错：stderr 里的 "SQL error: ..." 回给模型自我修正
        return ToolResult(
            text=run.stderr.strip() or f"SQL error: exit code {run.return_code}",
            status=ToolStatus.OK,
            metrics={"sql_error": 1.0, "sql_chars": float(len(sql))},
        )

    # ------------------------------------------------------------------
    # scorer 接口
    # ------------------------------------------------------------------
    def last_sql(self, instance_id: str) -> str | None:
        """这条轨迹里最后一次成功执行的 SQL（``release`` 后清空）。"""
        return self._last_sql.get(instance_id)
