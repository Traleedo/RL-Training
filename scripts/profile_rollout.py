"""测量 agentic 轨迹里「生成」和「logprob 重算」各占多少时间。

为什么必须分开测
----------------
``HFTurnBackend.generate_turn`` 一轮做两件事：

1. ``model.generate``：prefill 整段前缀 + 逐个 token 解码 —— 成本 ≈ a·prefix + b·new
2. 对「前缀 + 新生成」再跑一次 forward 取 logprob —— 成本 ≈ c·(prefix + new)²

第 2 步是纯冗余：同样的 KV 刚刚算过。而且它是**二次项**，轮次越多长得越快
（第 4 轮 prefix 到 1280，重算成本是第 1 轮的 6 倍以上）。

sglang 能省掉的恰好是这两段：radix cache 命中前缀（省 prefill）+ 直接返回
``output_token_logprobs``（省掉整个第 2 步）。所以「该不该上 sglang」这个问题
可以归约成：**第 2 步占总时间多少**。这个脚本就是量它。

用法
----
    # 真实模型（需要 GPU）
    python scripts/profile_rollout.py --config configs/rl/tool_agent.yaml

    # 无 GPU：用模拟后端验证脚本本身（数字是假的，流程是真的）
    python scripts/profile_rollout.py --backend mock

    # 只改几个参数
    python scripts/profile_rollout.py --turns 4 --new-tokens 256 --generations 8
"""

from __future__ import annotations

import argparse
import asyncio
import json
import sys
import time
from pathlib import Path
from typing import Any, Sequence

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT))

import torch  # noqa: E402

from core.base_tool import (  # noqa: E402
    BaseTool,
    OpenAIFunctionParametersSchema,
    OpenAIFunctionPropertySchema,
    OpenAIFunctionSchema,
    OpenAIFunctionToolSchema,
    ToolResult,
)
from models.tool_agent_rollout import (  # noqa: E402
    HFTurnBackend,
    ToolAgentRolloutEngine,
    TurnSample,
    _as_id_list,
)

DEFAULT_PROMPT = (
    "一个水池有甲、乙两个进水管，单独开甲管 6 小时注满，单独开乙管 4 小时注满。"
    "两管同时开，多少小时能注满？请先用 Python 计算，再给出最终答案。"
)

FENCE = "```python\nprint(12 / 5)\n```"
ANSWER = "两管同时开需要 2.4 小时。"


# =====================================================================
# 假工具：不引入网络噪声（要测的是 GPU 时间，不是沙箱延迟）
# =====================================================================
class DelayedTool(BaseTool):
    """固定延迟的假执行器。``delay_ms=0`` 时纯本地，专测生成侧。"""

    def __init__(self, delay_ms: float = 0.0) -> None:
        super().__init__("python_exec", description="profiling stand-in")
        self.delay_ms = float(delay_ms)
        self.calls = 0
        self.total_s = 0.0

    def get_openai_schema(self) -> OpenAIFunctionToolSchema:
        return OpenAIFunctionToolSchema(
            type="function",
            function=OpenAIFunctionSchema(
                name="python_exec",
                description="Execute Python code.",
                parameters=OpenAIFunctionParametersSchema(
                    type="object",
                    properties={"code": OpenAIFunctionPropertySchema(type="string")},
                    required=["code"],
                ),
            ),
        )

    async def execute(self, instance_id: str, parameters: dict, **kw: Any) -> ToolResult:
        t0 = time.perf_counter()
        if self.delay_ms > 0:
            await asyncio.sleep(self.delay_ms / 1000.0)
        self.calls += 1
        self.total_s += time.perf_counter() - t0
        return ToolResult(text="2.4")


# =====================================================================
# 模拟后端：没有 GPU 时验证脚本本身（耗时是构造出来的，不是测量值）
# =====================================================================
class CharTokenizer:
    """可逆的字符级分词器。id = ord(ch) + 3，0/1/2 留给 pad/eos/bos。"""

    pad_token_id = 0
    eos_token_id = 1
    _OFF = 3

    def apply_chat_template(self, messages, tokenize=False, add_generation_prompt=True):
        parts = [f"<|{m['role']}|>{m['content']}" for m in messages]
        if add_generation_prompt:
            parts.append("<|assistant|>")
        return "".join(parts)

    def __call__(self, text: str, add_special_tokens: bool = False):
        return {"input_ids": [ord(c) + self._OFF for c in text]}

    def encode(self, text: str) -> list[int]:
        return [ord(c) + self._OFF for c in text]

    def decode(self, ids: Any, skip_special_tokens: bool = False) -> str:
        return "".join(chr(int(i) - self._OFF) for i in ids if int(i) >= self._OFF)


class MockTurnBackend:
    """按轮次吐围栏/答案，耗时按「a·prefix + b·new + c·L²」构造。

    存在的意义：没有 GPU 时也能把 `_report()` 的表格、拟合、结论跑通一遍，
    免得真机上第一次运行才发现脚本自己有 bug。**它输出的数字没有任何意义。**
    """

    name = "mock-turn"
    A = 0.02        # ms / prefill token
    B = 0.9         # ms / decode token
    C = 4.0e-4      # ms / (full²)  —— 重算的二次项（量级对齐真实 0.5B）

    def __init__(self, tokenizer: CharTokenizer, *, turns: int = 4) -> None:
        self.tokenizer = tokenizer
        self.turns = int(turns)
        self.profile = True
        self.timings: list[dict[str, float]] = []

    def generate_turn(self, prompt_ids, *, max_new_tokens, temperature, top_p) -> TurnSample:
        prompt_text = self.tokenizer.decode(prompt_ids)
        turn = max(prompt_text.count("<|assistant|>") - 1, 0)
        text = FENCE if turn < self.turns - 1 else ANSWER
        ids = self.tokenizer.encode(text)[: int(max_new_tokens)]

        prefix = len(prompt_ids)
        new = len(ids)
        gen_ms = self.A * prefix + self.B * new
        lp_ms = self.C * (prefix + new) ** 2
        time.sleep((gen_ms + lp_ms) / 1000.0)
        self.timings.append(
            {
                "prompt_tokens": float(prefix),
                "new_tokens": float(new),
                "generate_ms": gen_ms,
                "logprob_ms": lp_ms,
            }
        )
        return TurnSample(token_ids=ids, text=text, token_logprobs=[-0.5] * new)


# =====================================================================
# 真实模型
# =====================================================================
def _count_subseq(haystack: Sequence[int], needle: Sequence[int]) -> int:
    """统计 needle 在 haystack 里作为连续子序列出现的次数。"""
    if not needle or len(needle) > len(haystack):
        return 0
    n = len(needle)
    return sum(
        1 for i in range(len(haystack) - n + 1)
        if list(haystack[i:i + n]) == list(needle)
    )


class ForcedToolCallBackend:
    """真实生成，但前 N 轮若模型没写围栏，就换成一段等长的围栏替身。

    为什么需要：0.5B 模型经常第一轮就「直接给答案」，整条轨迹只有一轮，
    测不到第 4 轮的二次项。这个包装保留**真实的 generate 与重算耗时**
    （两段都真的跑了模型），只把「内容」换成一个合法的工具调用，让多轮
    循环能走下去；围栏长度固定，等于把「模型这轮写多长」这个变量按住不动。

    轮次用「prompt 里出现过几次 FENCE 的 token 序列」来判定 —— 内容驱动，
    不依赖 chat 模板的具体分隔符，也不依赖调用顺序（并发下顺序不可靠）。
    """

    name = "hf-forced"

    def __init__(self, inner: Any, tokenizer: Any, *, force_turns: int) -> None:
        self._inner = inner
        self._tok = tokenizer
        self.force_turns = int(force_turns)
        self.profile = True
        self.timings = inner.timings           # 共用同一个 list
        self._needle = self._encode(FENCE)

    def _encode(self, text: str) -> list[int]:
        return _as_id_list(self._tok(text, add_special_tokens=False))

    def generate_turn(self, prompt_ids, *, max_new_tokens, temperature, top_p) -> TurnSample:
        sample = self._inner.generate_turn(
            prompt_ids,
            max_new_tokens=max_new_tokens,
            temperature=temperature,
            top_p=top_p,
        )
        turn = _count_subseq(prompt_ids, self._needle)
        if turn >= self.force_turns or "```" in sample.text:
            return sample

        ids = self._needle
        if self.timings:
            # 真实耗时可留，但「生成了多少 token」要按实际写进序列的算，
            # 否则拟合里 x 与 y 不对应。
            self.timings[-1]["new_tokens"] = float(len(ids))
        return TurnSample(token_ids=ids, text=FENCE, token_logprobs=[-0.1] * len(ids))


def load_engine(args: argparse.Namespace) -> tuple[ToolAgentRolloutEngine, Any, Any]:
    from core.config import load_config
    from models.hf_common import load_causal_lm

    cfg = load_config(ROOT / args.config)
    rollout = cfg.get("rollout", {})

    from omegaconf import OmegaConf

    overrides = {}
    if args.model:
        overrides["name_or_path"] = args.model
    if args.dtype:
        overrides["dtype"] = args.dtype          # CPU 冒烟要 float32
    model_cfg = OmegaConf.merge(cfg.model, overrides) if overrides else cfg.model

    model, tokenizer = load_causal_lm(model_cfg)
    model.eval()

    # hf_common._from_pretrained 只做 .to(dtype)，**不搬到任何设备**，
    # 模型默认留在 CPU。不显式移动的话，装了 CUDA 版 torch 也仍然在 CPU 上
    # 跑 —— 测出来的数字全是假的，而且看起来完全正常。
    if args.device and args.device != "auto":
        device = torch.device(args.device)
    else:
        device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    model = model.to(device)
    print(f"设备：{device}"
          + (f"（{torch.cuda.get_device_name(device)}）" if device.type == "cuda" else ""))

    backend: Any = HFTurnBackend(model, tokenizer, do_sample=True, profile=True)
    if args.force_turns:
        backend = ForcedToolCallBackend(backend, tokenizer, force_turns=args.force_turns)

    engine = ToolAgentRolloutEngine(
        backend=backend,
        tokenizer=tokenizer,
        tools=[DelayedTool(args.tool_delay_ms)],
        max_turns=args.turns,
        max_total_tokens=args.max_total_tokens,
        max_new_tokens=args.new_tokens,
        num_generations=args.generations,
        max_tool_seconds=args.tool_delay_ms / 1000.0 + 5.0,
        system_prompt=None,          # 用引擎默认的 tool 说明
        observation_role=str(rollout.get("observation_role", "tool")),
    )
    return engine, backend, tokenizer


def build_mock(args: argparse.Namespace) -> tuple[ToolAgentRolloutEngine, Any, Any]:
    tok = CharTokenizer()
    backend = MockTurnBackend(tok, turns=args.turns)
    engine = ToolAgentRolloutEngine(
        backend=backend,
        tokenizer=tok,
        tools=[DelayedTool(args.tool_delay_ms)],
        max_turns=args.turns,
        max_total_tokens=args.max_total_tokens,
        max_new_tokens=args.new_tokens,
        num_generations=args.generations,
        system_prompt="You can run Python by writing a ```python fenced block.",
    )
    return engine, backend, tok


# =====================================================================
# 报告
# =====================================================================
def _fit(rows: list[dict[str, float]]):
    """generate_ms ≈ a·prefill + b·new 的最小二乘。返回 (a, b) 或 None。"""
    try:
        import numpy as np
    except ImportError:
        return None
    if len(rows) < 3:
        return None
    X = np.array([[r["prompt_tokens"], r["new_tokens"]] for r in rows], dtype=float)
    y = np.array([r["generate_ms"] for r in rows], dtype=float)
    if np.linalg.matrix_rank(X) < 2:      # 只有一种长度组合，拟合无意义
        return None
    coef, *_ = np.linalg.lstsq(X, y, rcond=None)
    return float(coef[0]), float(coef[1])


def report(
    timings: list[dict[str, float]],
    wall_s: float,
    tool_s: float,
    tool_calls: int,
    *,
    mock: bool,
) -> dict[str, Any]:
    if not timings:
        print("\n没有采集到任何轮次（模型第一轮就没生成 token）。")
        return {}

    gen = sum(t["generate_ms"] for t in timings) / 1000.0
    lp = sum(t["logprob_ms"] for t in timings) / 1000.0
    total_calls = len(timings)
    lp_share = lp / (gen + lp) if (gen + lp) else 0.0

    print(f"\n{'=' * 74}")
    print("逐次明细（按实际生成顺序）")
    print(f"{'#':>3} {'prompt':>7} {'new':>5} {'generate':>10} {'logprob':>10} {'重算占比':>9}")
    for i, t in enumerate(timings, 1):
        p, n = int(t["prompt_tokens"]), int(t["new_tokens"])
        g, l = t["generate_ms"], t["logprob_ms"]
        share = l / (g + l) * 100 if (g + l) else 0.0
        print(f"{i:>3} {p:>7} {n:>5} {g:>9.1f}ms {l:>9.1f}ms {share:>8.1f}%")

    print(f"\n{'=' * 74}")
    print("汇总")
    print(f"  调用次数      {total_calls}")
    print(f"  生成耗时      {gen:>7.2f}s   {gen / (gen + lp) * 100:>5.1f}%  ← prefill + decode")
    print(f"  重算耗时      {lp:>7.2f}s   {lp_share * 100:>5.1f}%  ← 纯冗余，sglang 可完全省掉")
    print(f"  工具等待      {tool_s:>7.2f}s   {tool_s / wall_s * 100 if wall_s else 0:>5.1f}%  （{tool_calls} 次）")
    print(f"  总墙钟        {wall_s:>7.2f}s")

    fit = _fit(timings)
    payload: dict[str, Any] = {
        "calls": total_calls,
        "generate_s": round(gen, 3),
        "logprob_s": round(lp, 3),
        "tool_s": round(tool_s, 3),
        "wall_s": round(wall_s, 3),
        "logprob_share": round(lp_share, 4),
        "mock": mock,
    }

    if fit:
        a, b = fit
        prefill_total = sum(t["prompt_tokens"] for t in timings)
        new_total = sum(t["new_tokens"] for t in timings)
        hit = b * new_total / 1000.0                 # 前缀全命中，只剩 decode
        print(f"\n  拟合 generate ≈ {a:.3f}·prefill + {b:.3f}·new  (ms)")
        print(f"    prefill 合计 {prefill_total:.0f} token → {a * prefill_total / 1000:.2f}s")
        print(f"    decode  合计 {new_total:.0f} token → {b * new_total / 1000:.2f}s")
        print(f"    若 radix cache 全命中，生成侧 {gen:.2f}s → {hit:.2f}s "
              f"（-{(1 - hit / gen) * 100 if gen else 0:.0f}%）")
        payload.update({"fit_a_ms_per_prefill": round(a, 5), "fit_b_ms_per_decode": round(b, 5)})
    else:
        hit = gen

    saved = (gen - hit) + lp
    after = max(wall_s - saved, 0.0)
    print(f"\n{'=' * 74}")
    print("估算：sglang 接管后（省掉重算 + 前缀命中）")
    print(f"  总墙钟 {wall_s:.2f}s → {after:.2f}s"
          f"（-{saved / wall_s * 100 if wall_s else 0:.0f}%，理想上限）")
    print(f"  可省下的时间：重算 {lp:.2f}s + prefill {max(gen - hit, 0):.2f}s")
    payload.update({"projected_wall_s": round(after, 3)})

    print(f"\n{'=' * 74}")
    if lp_share >= 0.30:
        print(f"结论：重算占 {lp_share * 100:.0f}%。接 sglang 是明确的正收益，先做这一件。")
    elif lp_share >= 0.15:
        print(f"结论：重算占 {lp_share * 100:.0f}%。收益中等，建议和「去掉生成锁」一起做。")
    else:
        print(f"结论：重算只占 {lp_share * 100:.0f}%。瓶颈不在重算，先看 decode 和并发。")
    if mock:
        print("（mock 后端：以上数字是构造出来的，只用于验证脚本流程）")
    return payload


# =====================================================================
def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default="configs/rl/tool_agent.yaml")
    ap.add_argument("--backend", choices=["hf", "mock"], default="hf")
    ap.add_argument("--model", default=None, help="覆盖 model.name_or_path")
    ap.add_argument("--dtype", default=None, help="覆盖 model.dtype（CPU 冒烟用 float32）")
    ap.add_argument("--device", default="auto", help="auto / cuda / cuda:0 / cpu")
    ap.add_argument("--turns", type=int, default=4)
    ap.add_argument("--new-tokens", dest="new_tokens", type=int, default=256)
    ap.add_argument("--max-total-tokens", dest="max_total_tokens", type=int, default=2048)
    ap.add_argument("--generations", type=int, default=4, help="num_generations（并发轨迹数）")
    ap.add_argument("--tool-delay-ms", dest="tool_delay_ms", type=float, default=0.0)
    ap.add_argument("--force-turns", dest="force_turns", type=int, default=0,
                    help="前 N 轮强制带工具调用（模型不写围栏时补一个替身），0=不干预")
    ap.add_argument("--prompt", default=DEFAULT_PROMPT)
    ap.add_argument("--json", default=None, help="把汇总写到这个路径")
    args = ap.parse_args()

    import components  # noqa: F401  触发组件注册

    if args.backend == "mock":
        engine, backend, _ = build_mock(args)
    else:
        engine, backend, _ = load_engine(args)

    t0 = time.perf_counter()
    try:
        engine.generate([args.prompt], num_generations=args.generations)
    finally:
        wall = time.perf_counter() - t0
        engine.close()

    tool = next(iter(engine._tools.values()))
    payload = report(
        backend.timings,
        wall,
        tool.total_s,
        tool.calls,
        mock=args.backend == "mock",
    )
    if args.json and payload:
        Path(args.json).write_text(json.dumps(payload, indent=2), encoding="utf-8")
        print(f"\n已写入 {args.json}")


if __name__ == "__main__":
    main()
