"""下载 GSM8K，抽出 question + 最终答案，写成 RL prompt 池用的 JSONL。

产出 ``data/gsm8k_prompts.jsonl``，每行：

    {"prompt": "<题目>", "solutions": "<最终数字答案>"}

- ``prompt`` 走 normalize_prompt_only 的显式键路径，免配置进门；
- ``solutions`` 由 normalize_prompt_only 透传（answer 字段是其别名），
  经 rollout 引擎按组展开写进 ``F.SOLUTIONS``，供
  ``ruled_based_math_reward`` 判定正确性；
- GSM8K 原始 ``answer`` 是「分步推理 + ``#### 72``」的格式，答案藏在
  最后一段。这里只留 ``####`` 后面的最终数字——gold 里混着推理步骤会让
  math-verify 的解析变慢且更容易歧义。

幂等：输出文件已存在且行数 >= limit 时直接跳过（训练命令可以无脑重跑）。
下载顺序 ModelScope 直连（prefer 参数）→ HF 兜底，国内网络友好。
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from data.sources import load_rows  # noqa: E402

_FINAL_ANSWER = re.compile(r"####\s*(.+?)\s*$", re.MULTILINE)

SYSTEM_HINT = (
    "You are a careful math assistant. Solve the user's math problem step by "
    "step. You MUST respond in exactly this format:\n"
    "<think>\nYour step-by-step reasoning.\n</think>\n"
    "<answer>\nThe final numeric answer only.\n</answer>"
)


def extract_answer(raw: str) -> str:
    """从 GSM8K 的 answer 字段里抠出 ``####`` 后面的最终答案。"""
    match = _FINAL_ANSWER.search(raw)
    if match is None:
        raise ValueError(f"GSM8K answer 里找不到 '#### <答案>'：{raw[:120]!r}...")
    return match.group(1).strip()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--limit", type=int, default=500,
                        help="取多少条 prompt（GSM8K train 全量 7473 条）")
    parser.add_argument("--out", default="data/gsm8k_prompts.jsonl")
    args = parser.parse_args()

    out = Path(args.out)
    if out.exists():
        existing = sum(1 for line in out.read_text(encoding="utf-8").splitlines() if line.strip())
        if existing >= args.limit:
            print(f"✓ {out} 已有 {existing} 条 >= {args.limit}，跳过下载（幂等）")
            return 0

    # ModelScope 直连（国内网络），HF 只做兜底；ModelScope 镜像不需要 config 名
    source = {
        "type": "hub",
        "repo": "openai/gsm8k",
        "config": "main",
        "split": "train",
        "modelscope": "modelscope/gsm8k",
        "prefer": "modelscope",
    }
    print(f"下载 GSM8K（ModelScope 直连 → HF 兜底）……")
    rows = load_rows(source)
    print(f"  读到 {len(rows)} 行")

    written = dropped = 0
    with out.open("w", encoding="utf-8") as fh:
        for row in rows:
            question = str(row.get("question", "")).strip()
            if not question or written >= args.limit:
                if written < args.limit and not question:
                    dropped += 1
                continue
            try:
                answer = extract_answer(str(row["answer"]))
            except (KeyError, ValueError):
                dropped += 1
                continue
            fh.write(
                json.dumps(
                    {"prompt": question, "solutions": answer},
                    ensure_ascii=False,
                )
                + "\n"
            )
            written += 1

    print(f"✓ 写出 {written} 条 → {out}（丢弃 {dropped} 条：空题目或答案解析失败）")
    if written == 0:
        print("✗ 没写出任何数据，检查网络或手动下载 GSM8K")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
