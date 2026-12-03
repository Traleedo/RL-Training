"""Spider gold SQL → SFT 轨迹重放数据。

为什么是「重放」而不是让大模型采样
--------------------------------
gold SQL 本身就是满分动作：把它拼成引擎认的围栏调用格式，配上**真实执行
的观测**，得到格式对齐、答案正确、成本为零的 SFT 数据。大模型采样留作
二期（多样性更好的推理链），但冷启动用重放最快最稳。

格式与 RL rollout 的对齐是本脚本的命门
------------------------------------
- system prompt 用 ``render_tool_system_prompt`` 渲染（与引擎同一函数，
  同一围栏约定 ``​```sql````）——三方同源：RL prompt / 解析器 / SFT 数据；
- 观测文本用 ``build_sql_wrapper`` 在本地子进程跑出来——与沙箱执行的
  是**同一段 wrapper 代码**，输出格式（\\t 分隔表格 + ``[N rows]``）逐字
  一致；截断也复刻 SandboxClient 的头尾各半策略；
- 两种样本类型（``normalize_sft`` 只监督**最后一轮 assistant**，所以
  每种类型都要让目标行为落在最后一轮）：

  - **A 型（写查询）**：``[system, user, assistant]``，completion =
    简短引导 + ```` ```sql gold ```` 围栏 —— 教「读 schema 写 SQL」；
  - **B 型（读观测收尾）**：``[system, user, assistant(围栏), tool(观测),
    assistant]``，completion = 不带围栏的收尾文本 —— 教「看到观测后
    用纯文本结束回合」。RL 时模型若在观测后再写围栏会被再次执行、
    空耗 max_turns 预算，B 型就是防这个的。

用法（在仓库根目录跑）::

    python examples/sql_tool_agent/prepare_spider_sft.py \
        --limit 2000 --dev-limit 300

产出 ``train_sft_sql.jsonl`` / ``dev_sft_sql.jsonl``（messages 型记录，
直接给 ``configs`` 里 ``data: {type: sft, path: ...}`` 消费）。
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
for path in (str(ROOT / "src"), str(HERE)):
    if path not in sys.path:
        sys.path.insert(0, path)

from sql_tool import SqlTool, build_sql_wrapper  # noqa: E402
from core.sandbox_client import _truncate  # noqa: E402  与 RL 观测同一截断
from models.tool_agent_rollout import render_tool_system_prompt  # noqa: E402

_ROW_NOTE = re.compile(r"\[(\d+) rows")

#: A 型 completion 的引导语。刻意简短且确定性 —— SFT 教格式，不教文风。
_LEAD_IN = "I'll query the database to answer this question."


def make_system_prompt() -> str:
    """渲染 system prompt —— 与 RL 引擎完全同源（同一函数、同一约定）。"""
    # 只用 schema 渲染，不碰沙箱：注入假 client 即可构造
    tool = SqlTool({"sandbox": object()})
    return render_tool_system_prompt([tool], fence_lang="sql", parameter="sql")


def run_observation(seed_sql: str, gold_sql: str, *, max_output_chars: int) -> str:
    """本地子进程跑 wrapper，拿到与沙箱逐字一致的观测文本。"""
    wrapper = build_sql_wrapper(seed_sql, gold_sql, max_rows=20)
    proc = subprocess.run(
        [sys.executable, "-c", wrapper],
        capture_output=True,
        text=True,
        timeout=60,
    )
    if proc.returncode != 0:
        raise RuntimeError(f"gold SQL 本地执行失败：{proc.stderr.strip()[:200]}")
    stdout = proc.stdout.rstrip()
    if "[0 rows]" in stdout.splitlines()[-1]:
        raise RuntimeError("gold SQL 结果为空（数据准备时已校验过，不该发生）")
    return _truncate(stdout, max_output_chars)


def replay_record(record: dict, system_prompt: str, *, max_output_chars: int) -> list[dict]:
    """一条训练记录 → 一组 SFT 样本（A 型必出；B 型按需）。"""
    gold = record["solutions"]
    seed = (HERE / record["seed_file"]).read_text(encoding="utf-8")
    observation = run_observation(seed, gold, max_output_chars=max_output_chars)

    user = record["prompt"]
    call_turn = {
        "role": "assistant",
        "content": f"{_LEAD_IN}\n```sql\n{gold}\n```",
    }
    samples = [
        {   # A 型：教「读 schema → 写 ```sql 围栏」
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user},
                call_turn,
            ]
        }
    ]

    match = _ROW_NOTE.search(observation)
    rows = int(match.group(1)) if match else None
    if rows is not None:
        samples.append(
            {   # B 型：教「读观测 → 纯文本收尾（不再写围栏）」
                "messages": [
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user},
                    call_turn,
                    {"role": "tool", "content": observation},
                    {
                        "role": "assistant",
                        "content": (
                            f"The query returned {rows} row(s). The result "
                            "above contains the requested information, so "
                            "the task is complete."
                        ),
                    },
                ]
            }
        )
    return samples


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Spider gold SQL → SFT 轨迹重放")
    parser.add_argument("--train", default=str(HERE / "train_sql.jsonl"))
    parser.add_argument("--dev", default=str(HERE / "dev_sql.jsonl"))
    parser.add_argument("--train-limit", type=int, default=2000)
    parser.add_argument("--dev-limit", type=int, default=300)
    parser.add_argument("--max-output-chars", type=int, default=4000,
                        help="观测截断上限（与 rollout 配置的 max_output_chars 一致）")
    args = parser.parse_args(argv)

    system_prompt = make_system_prompt()
    print(f"system prompt：{len(system_prompt)} 字符（render_tool_system_prompt 渲染）")

    for src_path, limit, out_name in (
        (args.train, args.train_limit, "train_sft_sql.jsonl"),
        (args.dev, args.dev_limit, "dev_sft_sql.jsonl"),
    ):
        records = [json.loads(line) for line in Path(src_path).read_text(encoding="utf-8").splitlines()]
        records = records[:limit]
        written = skipped = 0
        out_path = HERE / out_name
        with out_path.open("w", encoding="utf-8") as fh:
            for record in records:
                try:
                    samples = replay_record(
                        record, system_prompt, max_output_chars=args.max_output_chars
                    )
                except (OSError, RuntimeError, KeyError) as exc:
                    skipped += 1
                    continue
                for sample in samples:
                    fh.write(json.dumps(sample, ensure_ascii=False) + "\n")
                    written += 1
        print(f"{Path(src_path).name}: {len(records)} 题 → {written} 条 SFT 样本"
              f"（跳过 {skipped}）→ {out_path.name}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
