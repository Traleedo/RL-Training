"""sql_agent 评测脚本：在留出集（dev_sql.jsonl）上量化训练效果。

用法（云端，仓库根目录）::

    # 评测 RL 300 步的 checkpoint（基于 ../Qwen_sql 加载 actor 权重）
    python examples/sql_tool_agent/eval_sql.py \
        --model ../Qwen_sql \
        --checkpoint checkpoints/sql_agent/step_00000300 \
        --limit 100

    # 评测导出过的 HF 目录
    python examples/sql_tool_agent/eval_sql.py --model Qwen_sql_rl_step300

    # 对照基线：SFT 原模型（量化 RL 带来了多少提升必须有这一组）
    python examples/sql_tool_agent/eval_sql.py --model ../Qwen_sql --limit 100

    # 逐字对比两条轨迹
    python examples/sql_tool_agent/eval_sql.py --model ... --limit 5 --verbose

设计说明
--------
1. **不需要沙箱**：SQL 在本进程用 sqlite3 从同一份 seed 重建 :memory: 库
   执行（与 sql_execution_reward 的 scorer 同一套代码），比对 gold 结果集。
2. **agent 模式逐字复刻训练世界**：观察文本格式与沙箱 wrapper 完全一致
   （``列名\\t行值`` + ``[N rows]`` 标注 + ``SQL error: ...``），tool 消息
   走 Qwen 模板的 ``<tool_response>`` 渲染——模型看到的观测分布与 RL 时相同。
3. **指标口径与训练奖励一致**：列名（小写）+ 行多重集合签名，顺序无关；
   gold 执行失败/为空的题按 bad item 剔除（不计入分母，单独报告）。
"""

from __future__ import annotations

import argparse
import json
import random
import sqlite3
import sys
import time
from pathlib import Path

import torch

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent.parent))          # 仓库根（src 在里面）

from examples.sql_tool_agent.sql_execution_reward import (  # noqa: E402
    _result_signature,
    execute_script_last_select,
    extract_last_sql,
)

# 训练时的 system prompt（与 dev_sft_sql.jsonl / SFT 数据逐字一致）
SYSTEM_PROMPT = (
    "You are a reasoning assistant that can run code.\n\n"
    "Available tools: sql_exec.\n"
    "- sql_exec: Run SQLite statements against the task database\n\n"
    "To use a tool, write a single fenced code block:\n\n"
    "```sql\n# your sql here\n```\n\n"
    "The code runs in an isolated sandbox and its stdout/stderr is appended "
    "as an observation. You can call the tool multiple times.\n"
    "When you already know the final answer, reply with the answer and do "
    "NOT write a code block — that ends the episode."
)

MAX_ROWS = 20                # 与沙箱 sql_exec 配置一致
EXEC_TIMEOUT_S = 10.0        # 单条 SQL 本地执行超时


# ----------------------------------------------------------------------
# 本地执行：复刻沙箱 wrapper 的输出世界
# ----------------------------------------------------------------------
def run_sql_locally(seed: str, sql: str) -> str:
    """种子重建 :memory: 库执行脚本，返回与沙箱 wrapper 相同格式的 stdout。"""
    conn = sqlite3.connect(":memory:")
    try:
        conn.executescript(seed)
        try:
            last = execute_script_last_select(
                conn, sql, deadline=time.monotonic() + EXEC_TIMEOUT_S
            )
        except sqlite3.OperationalError as exc:
            if "interrupted" in str(exc).lower():
                return (
                    f"Error: query timed out after {EXEC_TIMEOUT_S:g}s "
                    f"(check for expensive scans or missing LIMIT)"
                )
            return f"SQL error: {exc}"
        except sqlite3.Error as exc:
            return f"SQL error: {exc}"
        if last is None:
            return "NO_RESULT: no SELECT in script"
        cols, rows = last
        rows = rows[:MAX_ROWS]
        lines = ["\t".join(cols)]
        lines += [
            "\t".join("NULL" if v is None else str(v) for v in row) for row in rows
        ]
        suffix = f" (truncated at {MAX_ROWS})" if len(rows) == MAX_ROWS else ""
        lines.append(f"[{len(rows)} rows]{suffix}")
        return "\n".join(lines)
    finally:
        conn.close()


def run_gold_locally(seed: str, gold: str) -> tuple | None:
    """执行 gold，返回 (cols, rows) 或 None（执行失败 / 空结果 = 坏题）。"""
    conn = sqlite3.connect(":memory:")
    try:
        conn.executescript(seed)
        got = execute_script_last_select(
            conn, gold, deadline=time.monotonic() + EXEC_TIMEOUT_S
        )
        return got if got and got[1] else None
    except sqlite3.Error:
        return None
    finally:
        conn.close()


# ----------------------------------------------------------------------
# 模型加载
# ----------------------------------------------------------------------
def _load_tokenizer(auto_cls, model_path: str):
    """加载 tokenizer；容忍 LF 导出的 tokenizer_config.json 里
    extra_special_tokens 是 list 的问题（transformers 5.x 要求 dict，
    否则 ``'list' object has no attribute 'keys'``）—— 原地修正为等价的
    ``{token: token}`` 映射后重试。"""
    try:
        return auto_cls.from_pretrained(model_path)
    except (AttributeError, ImportError) as exc:
        # transformers 会把上面的 AttributeError 二次包装成 protobuf 的
        # ImportError（慢速 tokenizer 兜底路径），且原始消息可能被吞掉，
        # 所以两种都接、先修配置再说；不是这个问题则原样重抛。
        fixed = _fix_extra_special_tokens(model_path)
        if not fixed:
            raise
        return auto_cls.from_pretrained(model_path)


def _fix_extra_special_tokens(model_path: str) -> bool:
    """LF 导出的 tokenizer_config.json 里 extra_special_tokens 是 list，
    transformers 5.x 要求 dict（否则 ``'list' object has no attribute
    'keys'``）。就地修正为等价的 ``{token: token}`` 映射。返回是否修了。"""
    cfg_path = Path(model_path) / "tokenizer_config.json"
    if not cfg_path.exists():
        return False
    cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
    est = cfg.get("extra_special_tokens")
    if not isinstance(est, list):
        return False
    cfg["extra_special_tokens"] = {t: t for t in est}
    cfg_path.write_text(
        json.dumps(cfg, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(f"已修正 {cfg_path} 的 extra_special_tokens（list → dict）")
    return True


def load_model(model_path: str, checkpoint: str | None, device: str):
    from transformers import AutoModelForCausalLM, AutoTokenizer

    tok = _load_tokenizer(AutoTokenizer, model_path)
    model = AutoModelForCausalLM.from_pretrained(
        model_path, torch_dtype=torch.bfloat16
    )
    if checkpoint:
        state = torch.load(checkpoint, map_location="cpu", weights_only=False)
        sd = dict(state.actor)
        first = next(iter(sd))
        if first.startswith("module."):
            sd = {k.removeprefix("module."): v for k, v in sd.items()}
        missing, unexpected = [], []
        try:
            model.load_state_dict(sd, strict=True)
        except RuntimeError as exc:
            # 键名可能带 hf 前缀差异：报错时把差异打出来帮助定位
            model_sd = model.state_dict()
            missing = [k for k in model_sd if k not in sd]
            unexpected = [k for k in sd if k not in model_sd]
            raise RuntimeError(
                f"checkpoint 权重对不上：missing={missing[:5]}... "
                f"unexpected={unexpected[:5]}...（原始错误：{exc}）"
            ) from exc
        print(f"已加载 checkpoint：{checkpoint}（step={state.step}）")
    model.to(device).eval()
    return model, tok


# ----------------------------------------------------------------------
# 生成
# ----------------------------------------------------------------------
@torch.no_grad()
def chat_generate(model, tok, messages: list[dict], *, max_new_tokens: int,
                  temperature: float, device: str) -> str:
    prompt = tok.apply_chat_template(
        messages, tokenize=True, add_generation_prompt=True, return_tensors="pt"
    ).to(device)
    do_sample = temperature > 0
    out = model.generate(
        prompt,
        max_new_tokens=max_new_tokens,
        do_sample=do_sample,
        temperature=temperature if do_sample else None,
        top_p=0.95 if do_sample else None,
        pad_token_id=tok.pad_token_id or tok.eos_token_id,
    )
    gen = out[0][prompt.shape[1]:]
    return tok.decode(gen, skip_special_tokens=True)


def solve_one(model, tok, record: dict, seed: str, *, mode: str,
              max_turns: int, max_new_tokens: int, temperature: float,
              device: str) -> dict:
    """解一道题，返回轨迹与结果分类。"""
    gold = run_gold_locally(seed, record["solutions"])
    if gold is None:
        return {"status": "gold_fail"}

    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": record["prompt"]},
    ]
    turns: list[dict] = []
    n_tool_calls = 0
    final_text = ""

    for turn in range(max_turns):
        text = chat_generate(
            model, tok, messages, max_new_tokens=max_new_tokens,
            temperature=temperature, device=device,
        )
        turns.append({"role": "assistant", "text": text})
        sql = extract_last_sql(text)
        if sql is None:
            final_text = text
            break
        # 有围栏 = 工具调用：本地执行，观察文本逐字复刻沙箱 wrapper
        n_tool_calls += 1
        obs = run_sql_locally(seed, sql)
        turns[-1]["sql"] = sql
        turns[-1]["observation"] = obs
        if mode == "agent" and turn < max_turns - 1:
            messages.append({"role": "assistant", "content": text})
            messages.append({"role": "tool", "content": obs})
        else:
            # single 模式：一次生成定胜负（观察只记录，不回给模型）
            final_text = text
            break
    else:
        final_text = turns[-1]["text"] if turns else ""

    # 计分：取整条轨迹最后一个 SQL 围栏（与训练 scorer 同口径）
    all_text = "\n".join(t["text"] for t in turns)
    sql = extract_last_sql(all_text)
    if sql is None:
        status = "no_sql"
    else:
        got = None
        try:
            conn = sqlite3.connect(":memory:")
            conn.executescript(seed)
            got = execute_script_last_select(
                conn, sql, deadline=time.monotonic() + EXEC_TIMEOUT_S
            )
            conn.close()
        except sqlite3.Error:
            got = "error"
        if got == "error" or got is None:
            status = "sql_error"
        elif _result_signature(got[0], got[1]) == _result_signature(gold[0], gold[1]):
            status = "correct"
        else:
            status = "mismatch"

    return {
        "status": status,
        "db_id": record.get("db_id"),
        "n_tool_calls": n_tool_calls,
        "n_turns": len(turns),
        "turns": turns,
        "gold_sql": record["solutions"],
    }


# ----------------------------------------------------------------------
# 主流程
# ----------------------------------------------------------------------
def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--model", default="../Qwen_sql", help="HF 模型目录")
    ap.add_argument("--checkpoint", default=None, help="训练存档（TrainerState），加载到 --model 上")
    ap.add_argument("--data", default=str(HERE / "dev_sql.jsonl"))
    ap.add_argument("--seed-root", default=str(HERE))
    ap.add_argument("--mode", choices=["agent", "single"], default="agent",
                    help="agent=多轮工具循环（与 RL 一致）；single=单次生成定胜负")
    ap.add_argument("--max-turns", type=int, default=6)
    ap.add_argument("--max-new-tokens", type=int, default=512)
    ap.add_argument("--temperature", type=float, default=0.0,
                    help="0 = 贪心（评测推荐）；>0 = 采样")
    ap.add_argument("--limit", type=int, default=0, help="只测前 N 条（0=全部 156 条）")
    ap.add_argument("--shuffle", action="store_true", help="随机打乱（配合 --seed）")
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--device", default=None, help="cuda / cpu，默认自动")
    ap.add_argument("--out", default=None, help="逐题详情 JSONL 输出路径")
    ap.add_argument("--json-out", default=None,
                    help="逐题详情 JSON 数组输出路径（含轨迹全文）")
    ap.add_argument("--verbose", action="store_true", help="打印每条轨迹")
    args = ap.parse_args()

    device = args.device or ("cuda" if torch.cuda.is_available() else "cpu")
    records = [json.loads(line) for line in open(args.data, encoding="utf-8")]
    if args.shuffle:
        random.Random(args.seed).shuffle(records)
    if args.limit > 0:
        records = records[: args.limit]
    print(f"评测 {len(records)} 条（mode={args.mode}, temp={args.temperature}, "
          f"device={device}）")

    model, tok = load_model(args.model, args.checkpoint, device)

    seed_cache: dict[str, str] = {}
    counts = {"correct": 0, "mismatch": 0, "sql_error": 0,
              "no_sql": 0, "gold_fail": 0}
    tool_calls_total = 0
    details = []
    t0 = time.time()

    for i, rec in enumerate(records):
        sf = rec.get("seed_file")
        if sf not in seed_cache:
            seed_cache[sf] = (Path(args.seed_root) / sf).read_text(encoding="utf-8")
        r = solve_one(model, tok, rec, seed_cache[sf], mode=args.mode,
                      max_turns=args.max_turns,
                      max_new_tokens=args.max_new_tokens,
                      temperature=args.temperature, device=device)
        if r["status"] == "gold_fail":
            counts["gold_fail"] += 1
            print(f"[{i + 1}/{len(records)}] gold_fail（坏题，剔除）")
            continue
        counts[r["status"]] += 1
        tool_calls_total += r.get("n_tool_calls", 0)
        details.append({"index": i, **r})
        marker = {"correct": "✓", "mismatch": "≠", "sql_error": "✗",
                  "no_sql": "-"}[r["status"]]
        print(f"[{i + 1}/{len(records)}] {marker} {r['status']:<9} "
              f"db={r.get('db_id')} tools={r.get('n_tool_calls')}")
        if args.verbose:
            for t in r.get("turns", []):
                print(f"  ── assistant ──\n{t['text']}")
                if "observation" in t:
                    print(f"  ── observation ──\n{t['observation']}")

    n_scored = len(records) - counts["gold_fail"]
    elapsed = time.time() - t0
    summary = {
        "model": args.model,
        "checkpoint": args.checkpoint,
        "mode": args.mode,
        "n_total": len(records),
        "n_scored": n_scored,
        "n_gold_fail": counts["gold_fail"],
        "accuracy": counts["correct"] / n_scored if n_scored else 0.0,
        "mismatch": counts["mismatch"] / n_scored if n_scored else 0.0,
        "sql_error": counts["sql_error"] / n_scored if n_scored else 0.0,
        "no_sql": counts["no_sql"] / n_scored if n_scored else 0.0,
        "sql_valid": (counts["correct"] + counts["mismatch"]) / n_scored
        if n_scored else 0.0,
        "avg_tool_calls": tool_calls_total / n_scored if n_scored else 0.0,
        "elapsed_s": round(elapsed, 1),
    }
    print("\n========== 汇总 ==========")
    for k, v in summary.items():
        print(f"  {k}: {v}")

    if args.out:
        with open(args.out, "w", encoding="utf-8") as f:
            for d in details:
                f.write(json.dumps(d, ensure_ascii=False) + "\n")
        print(f"逐题详情已写入 {args.out}")

    if args.json_out:
        with open(args.json_out, "w", encoding="utf-8") as f:
            json.dump(details, f, ensure_ascii=False, indent=2)
        print(f"JSON 数组已写入 {args.json_out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
