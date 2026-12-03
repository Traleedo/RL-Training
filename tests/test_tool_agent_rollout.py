"""``models.tool_agent_rollout`` 的契约测试。

这里的重点**不是**「循环能跑通」，而是三件容易静默出错的事：

1. **token 归属**：模型生成的 token ``response_mask=1``，环境塞进去的观测
   （工具输出、模板尾巴）``response_mask=0``。标错不会报错，只会让模型
   去拟合工具的输出，或者干脆把观测也当成策略动作 —— 梯度全是噪声。
2. **logprob 逐位对齐**：``rollout_logprobs`` 必须与 ``input_ids`` 同位置，
   观测位填 0，生成位是**该前缀下**的真实 logprob。错一位 ratio 就崩。
3. **下一轮的条件序列**：第二轮生成的 prompt 必须逐 token 等于
   ``第一轮 prompt + 已累积的 response``。这条不成立，「模型看到的」和
   「我们写进 batch 的」就是两个序列，之后的 ratio 全不可信。

用一个「字符 → id」的可逆假分词器：只有可逆才能断言拼接结果，而 ``FakeTokenizer``
的 sha256 编码是不可逆的（它自己也说明了这一点）。
"""

from __future__ import annotations

import asyncio
import threading
from typing import Any, Sequence

import pytest
import torch
from aiohttp import web

from components.tools.python_exec import PythonExecTool
from core import interfaces as F
from core.base_tool import (
    BaseTool,
    OpenAIFunctionParametersSchema,
    OpenAIFunctionPropertySchema,
    OpenAIFunctionSchema,
    OpenAIFunctionToolSchema,
    ToolResult,
    ToolStatus,
)
from core.batch import Batch
from core.tensor_ops import gather_token_logprobs
from models.tool_agent_rollout import (
    FencedCodeParser,
    HFTurnBackend,
    ToolAgentRolloutEngine,
    TurnSample,
    VllmTurnBackend,
)
from tests.fixtures.tiny_lm import TinyCausalLM

FENCE = "```python\n1 + 1\n```"
ANSWER = "答案: 2"


# =====================================================================
# 假分词器（可逆）
# =====================================================================
class CharTokenizer:
    """每个字符一个 token，且可逆 —— 于是拼接结果可以用字符串直接断言。"""

    pad_token_id = 0
    eos_token_id = 1
    vocab_size = 256

    def apply_chat_template(
        self,
        messages: Sequence[dict[str, str]],
        *,
        add_generation_prompt: bool = True,
        tokenize: bool = True,
        **kwargs: Any,
    ) -> Any:
        parts = [f"<|{m['role']}|>{m['content']}" for m in messages]
        if add_generation_prompt:
            parts.append("<|assistant|>")
        text = "".join(parts)
        return self.encode(text) if tokenize else text

    def __call__(self, text: str, *, add_special_tokens: bool = True, **kwargs: Any):
        return {"input_ids": self.encode(text)}

    #: id = ord(ch) + 3 —— 任意字符（含换行）都可逆，0/1/2 留给 pad/eos/bos
    _OFFSET = 3

    def encode(self, text: str) -> list[int]:
        return [ord(ch) + self._OFFSET for ch in text]

    def decode(self, ids: Any, skip_special_tokens: bool = False) -> str:
        return "".join(chr(int(i) - self._OFFSET) for i in ids if int(i) >= self._OFFSET)


# =====================================================================
# 假工具
# =====================================================================
class FakeTool(BaseTool):
    """记录调用参数；行为由 ``handler`` 决定。"""

    def __init__(self, handler=None, name: str = "python_exec") -> None:
        self.handler = handler or (lambda code: ToolResult(text=f"obs:{code}"))
        self.calls: list[str] = []
        self.created: list[str] = []
        self.released: list[str] = []
        super().__init__(name, description="fake code executor")

    def get_openai_schema(self) -> OpenAIFunctionToolSchema:
        return OpenAIFunctionToolSchema(
            type="function",
            function=OpenAIFunctionSchema(
                name="python_exec",
                description="fake",
                parameters=OpenAIFunctionParametersSchema(
                    type="object",
                    properties={"code": OpenAIFunctionPropertySchema(type="string")},
                    required=["code"],
                ),
            ),
        )

    async def create(self, instance_id: str, **kwargs: Any) -> None:
        self.created.append(instance_id)

    async def release(self, instance_id: str, **kwargs: Any) -> None:
        self.released.append(instance_id)

    async def execute(self, instance_id: str, parameters: dict, **kwargs: Any) -> ToolResult:
        code = parameters.get("code")
        self.calls.append(code)
        return self.handler(code)


class SleepyTool(FakeTool):
    def __init__(self, delay: float = 0.2, **kwargs: Any) -> None:
        self.delay = delay
        super().__init__(**kwargs)

    async def execute(self, instance_id: str, parameters: dict, **kwargs: Any) -> ToolResult:
        self.calls.append(parameters.get("code"))
        await asyncio.sleep(self.delay)
        return ToolResult(text="late")


# =====================================================================
# 脚本化后端：按 (prompt 文本, 第几轮) 出文本
# =====================================================================
class ScriptedBackend:
    """``script(prompt_text, turn) -> str``，用 prompt 文本区分不同轨迹。

    用「prompt 文本」而不是调用序号区分，是因为多条轨迹并发时调用顺序
    不稳定 —— 序号会让测试偶发失败，而偶发失败的测试比没有测试更糟。
    """

    name = "scripted"

    def __init__(self, tokenizer: CharTokenizer, script, *, logprob: float = -0.25) -> None:
        self.tokenizer = tokenizer
        self.script = script
        self.logprob = logprob
        self.prompts: list[list[int]] = []

    def generate_turn(self, prompt_ids, *, max_new_tokens, temperature, top_p) -> TurnSample:
        self.prompts.append(list(prompt_ids))
        prompt_text = self.tokenizer.decode(prompt_ids)
        # 每轮渲染都以 "<|assistant|>" 结尾，所以「已经出现了几个 assistant 头」
        # 就是当前轮次 —— 无状态，不依赖调用顺序（并发下顺序不稳定）。
        turn = max(prompt_text.count("<|assistant|>") - 1, 0)
        text = self.script(prompt_text, turn)
        ids = self.tokenizer.encode(text)
        return TurnSample(
            token_ids=ids,
            text=text,
            token_logprobs=[self.logprob] * len(ids),
        )


def _decode(prompt_ids: Sequence[int], tokenizer: CharTokenizer = CharTokenizer()) -> str:
    return tokenizer.decode(prompt_ids)


# =====================================================================
# 1. 两轮轨迹：mask / logprob / 下一轮 prefix
# =====================================================================
def test_two_turn_mask_logprob_and_prefix():
    tok = CharTokenizer()
    tool = FakeTool()
    backend = ScriptedBackend(tok, lambda text, turn: FENCE if turn == 0 else ANSWER)

    engine = ToolAgentRolloutEngine(
        backend=backend,
        tokenizer=tok,
        tools=[tool],
        max_turns=4,
        max_total_tokens=4096,
    )
    try:
        batch = engine.generate(["1+1 等于几"], num_generations=1, max_new_tokens=64)
    finally:
        engine.close()

    assert len(batch) == 1
    assert tool.calls == ["1 + 1\n"]          # 围栏正文原样传给工具
    assert tool.created == ["0/0"] and tool.released == ["0/0"]

    input_ids = batch[F.INPUT_IDS][0]
    mask = batch[F.RESPONSE_MASK][0]
    logprobs = batch[F.ROLLOUT_LOGPROBS][0]
    prompt_len = batch[F.PROMPT_LENGTHS][0]

    response_ids = input_ids[prompt_len:]
    response_mask = mask[prompt_len:]
    response_lp = logprobs[prompt_len:]

    gen_ids = tok.encode(FENCE)
    tail = "<|tool|>obs:1 + 1\n<|assistant|>"
    obs_ids = tok.encode(tail)
    answer_ids = tok.encode(ANSWER)

    # 整条 response = 第一轮生成 + 观测 + 第二轮生成（无围栏 → 自然结束）
    assert response_ids.tolist() == gen_ids + obs_ids + answer_ids
    assert response_mask.tolist() == (
        [1] * len(gen_ids) + [0] * len(obs_ids) + [1] * len(answer_ids)
    )
    # 观测位必须恰好是 0，生成位是后端给的 logprob
    assert response_lp.tolist() == (
        [-0.25] * len(gen_ids) + [0.0] * len(obs_ids) + [-0.25] * len(answer_ids)
    )

    # 第二轮的条件序列 = 第一轮 prompt + 当时已累积的 response（逐 token）
    assert len(backend.prompts) == 2
    assert backend.prompts[1] == backend.prompts[0] + gen_ids + obs_ids

    # response_texts 是给打分器看的「模型 + 环境」的完整可见文本
    text = batch[F.RESPONSE_TEXTS][0]
    assert FENCE in text and "obs:1 + 1" in text and ANSWER in text

    # 指标：每个轨迹一次工具调用、没有 INFRA、没有截断
    metrics = batch.get_metrics()
    assert metrics["tool/calls_per_traj"] == pytest.approx(1.0)
    assert metrics["tool/no_code_rate"] == pytest.approx(0.0)
    assert metrics["tool/infra_rate"] == pytest.approx(0.0)
    assert metrics["tool/truncated_rate"] == pytest.approx(0.0)
    assert metrics["tool/turns_mean"] == pytest.approx(2.0)


# =====================================================================
# 2. 没有围栏 = 自然结束（不调工具）
# =====================================================================
def test_no_fence_ends_naturally():
    tok = CharTokenizer()
    tool = FakeTool()
    backend = ScriptedBackend(tok, lambda text, turn: ANSWER)

    engine = ToolAgentRolloutEngine(backend=backend, tokenizer=tok, tools=[tool], max_turns=4)
    try:
        batch = engine.generate(["问题"], num_generations=1)
    finally:
        engine.close()

    assert tool.calls == []
    assert len(backend.prompts) == 1
    assert batch[F.RESPONSE_MASK].sum().item() == len(tok.encode(ANSWER))
    assert batch.get_metrics()["tool/no_code_rate"] == pytest.approx(1.0)
    assert batch["tool_turns"] == [1.0]


def test_system_prompt_fence_matches_code_tool():
    """system prompt 的围栏示例必须与解析器同一约定：sql_exec → ```sql。

    system prompt 是「教模型调用格式」的唯一教材，示例写 python 而解析器
    找 sql，模型照抄示例就永远解析不出调用 —— 这条是那次错位的回归哨兵。
    同时工具的 description（使用约定）也要进 prompt。
    """
    tok = CharTokenizer()
    sql_tool = FakeTool(name="sql_exec")
    backend = ScriptedBackend(tok, lambda text, turn: ANSWER)

    engine = ToolAgentRolloutEngine(
        backend=backend, tokenizer=tok, tools=[sql_tool],
        code_tool="sql_exec", max_turns=2,
    )
    try:
        system = engine._system_messages[0]["content"]
    finally:
        engine.close()

    assert "```sql" in system
    assert "```python" not in system
    assert "sql_exec: fake code executor" in system


# =====================================================================
# 2.5 prompt 记录侧数据 → batch 透传（solutions / seed_file / db_id）
# =====================================================================
def test_record_solutions_and_seed_refs_pass_through():
    """sql_execution_reward 的数据契约：solutions 写 F.SOLUTIONS，
    seed_file / db_id 逐行透传，行序与 batch 完全一致。"""
    tok = CharTokenizer()
    tool = FakeTool()
    backend = ScriptedBackend(tok, lambda text, turn: ANSWER)

    engine = ToolAgentRolloutEngine(backend=backend, tokenizer=tok, tools=[tool], max_turns=2)
    records = [
        {"text": "题一", "solutions": "SELECT 1",
         "seed_file": "seeds/a.sql", "db_id": "a"},
        {"text": "题二", "solutions": "SELECT 2",
         "seed_file": "seeds/b.sql", "db_id": "b"},
    ]
    try:
        batch = engine.generate(records, num_generations=2)
    finally:
        engine.close()

    # 按组展开：2 条记录 × 2 采样，组内同记录 → 逐行与 F.SOLUTIONS 对齐
    assert len(batch) == 4
    assert batch[F.SOLUTIONS] == ["SELECT 1", "SELECT 1", "SELECT 2", "SELECT 2"]
    assert batch["seed_file"] == ["seeds/a.sql"] * 2 + ["seeds/b.sql"] * 2
    assert batch["db_id"] == ["a"] * 2 + ["b"] * 2


def test_record_solutions_must_be_all_or_none():
    """一半记录带答案一半不带 → 显式报错（静默截断会让奖励悄悄变全零）。"""
    tok = CharTokenizer()
    tool = FakeTool()
    backend = ScriptedBackend(tok, lambda text, turn: ANSWER)

    engine = ToolAgentRolloutEngine(backend=backend, tokenizer=tok, tools=[tool], max_turns=2)
    records = [
        {"text": "带答案", "solutions": "SELECT 1"},
        {"text": "不带答案"},
    ]
    try:
        with pytest.raises(ValueError, match="solutions"):
            engine.generate(records, num_generations=1)
    finally:
        engine.close()


def test_str_prompts_do_not_write_solutions():
    """纯文本 prompt（无记录）→ 不写 solutions 字段，老路径行为不变。"""
    tok = CharTokenizer()
    tool = FakeTool()
    backend = ScriptedBackend(tok, lambda text, turn: ANSWER)

    engine = ToolAgentRolloutEngine(backend=backend, tokenizer=tok, tools=[tool], max_turns=2)
    try:
        batch = engine.generate(["裸问题"], num_generations=1)
    finally:
        engine.close()

    assert F.SOLUTIONS not in batch
    assert "seed_file" not in batch


# =====================================================================
# 3. max_turns 截断
# =====================================================================
def test_max_turns_caps_loop():
    tok = CharTokenizer()
    tool = FakeTool()
    backend = ScriptedBackend(tok, lambda text, turn: FENCE)

    engine = ToolAgentRolloutEngine(backend=backend, tokenizer=tok, tools=[tool], max_turns=3)
    try:
        batch = engine.generate(["永远在调工具"], num_generations=1)
    finally:
        engine.close()

    assert len(tool.calls) == 3
    assert len(backend.prompts) == 3
    assert batch["tool_turns"] == [3.0]
    assert batch["tool_truncated"] == [1.0]
    assert batch.get_metrics()["tool/truncated_rate"] == pytest.approx(1.0)


# =====================================================================
# 4. token 预算截断（prompt 也算在内）
# =====================================================================
def test_token_budget_stops_before_next_turn():
    tok = CharTokenizer()
    tool = FakeTool()
    backend = ScriptedBackend(tok, lambda text, turn: FENCE)

    engine = ToolAgentRolloutEngine(
        backend=backend, tokenizer=tok, tools=[tool], max_turns=8, min_new_tokens=16
    )
    # 先把第一轮跑完，再按实际长度把预算压到「刚好放不下第二轮」
    first = ScriptedBackend(tok, lambda text, turn: FENCE)
    probe = ToolAgentRolloutEngine(
        backend=first, tokenizer=tok, tools=[FakeTool()], max_turns=1, max_total_tokens=8192
    )
    try:
        probe_batch = probe.generate(["x"], num_generations=1)
    finally:
        probe.close()
    used_once = int(probe_batch[F.INPUT_IDS].shape[1])

    engine.max_total_tokens = used_once + 8          # 剩余预算 < min_new_tokens
    try:
        batch = engine.generate(["x"], num_generations=1)
    finally:
        engine.close()

    assert len(tool.calls) == 1                       # 第二轮没生成
    assert batch["tool_turns"] == [1.0]
    assert batch["tool_truncated"] == [1.0]
    assert batch[F.INPUT_IDS].shape[1] <= used_once + 8


# =====================================================================
# 5. 工具超时：归因给模型，循环继续
# =====================================================================
def test_tool_budget_timeout_is_observed_and_loop_continues():
    tok = CharTokenizer()
    tool = SleepyTool(delay=0.5)
    backend = ScriptedBackend(tok, lambda text, turn: FENCE if turn == 0 else ANSWER)

    engine = ToolAgentRolloutEngine(
        backend=backend, tokenizer=tok, tools=[tool], max_turns=4, max_tool_seconds=0.05
    )
    try:
        batch = engine.generate(["慢工具"], num_generations=1)
    finally:
        engine.close()

    text = batch[F.RESPONSE_TEXTS][0]
    assert "exceeded the" in text
    assert batch["tool_turns"] == [2.0]               # 超时之后仍然继续了第二轮
    assert batch.get_metrics()["tool/infra_rate"] == pytest.approx(0.0)


# =====================================================================
# 6. INFRA 丢整组（保住 Batch 的组完整性）
# =====================================================================
def test_infra_drops_whole_group():
    tok = CharTokenizer()
    tool = FakeTool(
        handler=lambda code: ToolResult(
            text="", status=ToolStatus.INFRA if "BAD" in (code or "") else ToolStatus.OK
        )
    )
    backend = ScriptedBackend(
        tok, lambda text, turn: "```python\nBAD\n```" if "BAD" in text else ANSWER
    )

    engine = ToolAgentRolloutEngine(backend=backend, tokenizer=tok, tools=[tool], max_turns=2)
    try:
        batch = engine.generate(["BAD", "GOOD"], num_generations=1)
    finally:
        engine.close()

    assert len(batch) == 1
    assert batch[F.PROMPT_TEXTS] == ["GOOD"]
    assert batch.meta["tool/dropped_groups"] == 1
    assert batch.get_metrics()["tool/infra_rate"] > 0


def test_all_infra_raises_instead_of_zero_reward():
    tok = CharTokenizer()
    tool = FakeTool(handler=lambda code: ToolResult(text="", status=ToolStatus.INFRA))
    backend = ScriptedBackend(tok, lambda text, turn: FENCE)

    engine = ToolAgentRolloutEngine(backend=backend, tokenizer=tok, tools=[tool], max_turns=2)
    try:
        with pytest.raises(RuntimeError, match="基础设施失败"):
            engine.generate(["x"], num_generations=1)
    finally:
        engine.close()


# =====================================================================
# 7. 组契约：num_generations > 1
# =====================================================================
def test_group_ids_contract_with_multiple_generations():
    tok = CharTokenizer()
    backend = ScriptedBackend(tok, lambda text, turn: ANSWER)

    engine = ToolAgentRolloutEngine(
        backend=backend, tokenizer=tok, tools=[FakeTool()], max_turns=2
    )
    try:
        batch = engine.generate(["甲", "乙"], num_generations=3)
    finally:
        engine.close()

    assert len(batch) == 6
    assert batch[F.GROUP_IDS].tolist() == [0, 0, 0, 1, 1, 1]
    assert batch[F.PROMPT_TEXTS] == ["甲", "甲", "甲", "乙", "乙", "乙"]
    assert batch.meta[F.NUM_GENERATIONS] == 3


# =====================================================================
# 8. 解析器
# =====================================================================
@pytest.mark.parametrize(
    "text, expected",
    [
        ("```python\nprint(1)\n```", "print(1)\n"),
        ("```py\nprint(1)\n```", "print(1)\n"),
        ("前缀\n```\nprint(1)\n```\n后缀", "print(1)\n"),
    ],
)
def test_parser_extracts_code(text, expected):
    call = FencedCodeParser(tool_name="python_exec").parse(text)
    assert call is not None
    name, parameters = call
    assert name == "python_exec"
    assert parameters["code"] == expected


def test_parser_ignores_unrelated_fences_and_empty_blocks():
    parser = FencedCodeParser(tool_name="python_exec")
    assert parser.parse("没有代码，答案是 2。") is None
    assert parser.parse("```bash\nls\n```") is None       # 语言不对
    assert parser.parse("```python\n\n```") is None       # 空块


# =====================================================================
# 9. HF 后端：logprob 与最终 input_ids 自洽（ratio == 1 的前提）
# =====================================================================
class _GreedyTinyLM(TinyCausalLM):
    """给 TinyCausalLM 补一个最小的 ``generate``（贪心解码）。

    真实 HF 的 ``generate`` 不在依赖里，但这里要验证的**不是**采样逻辑，
    而是「生成之后重算的 logprob 是否落在正确的偏移上」。
    """

    def generate(
        self,
        input_ids: torch.Tensor,
        attention_mask: torch.Tensor | None = None,
        *,
        max_new_tokens: int = 8,
        do_sample: bool = False,
        temperature: float = 1.0,
        top_p: float = 1.0,
        pad_token_id: int = 0,
        eos_token_id: int | None = None,
        **kwargs: Any,
    ) -> torch.Tensor:
        ids = input_ids
        mask = attention_mask
        for _ in range(int(max_new_tokens)):
            logits = self(input_ids=ids, attention_mask=mask).logits[:, -1]
            nxt = logits.argmax(dim=-1, keepdim=True)
            ids = torch.cat([ids, nxt], dim=1)
            if mask is not None:
                mask = torch.cat([mask, torch.ones_like(nxt)], dim=1)
            if eos_token_id is not None and bool((nxt == int(eos_token_id)).all()):
                break
        return ids


def test_hf_backend_logprobs_align_with_batch():
    torch.manual_seed(0)
    tok = CharTokenizer()
    model = _GreedyTinyLM(
        vocab_size=160, d_model=32, nhead=2, n_layers=1, max_positions=256
    ).eval()

    engine = ToolAgentRolloutEngine(
        model=model,
        tokenizer=tok,
        tools=[FakeTool()],
        system_prompt="sys",
        max_turns=1,
        max_new_tokens=4,
        max_total_tokens=512,
    )
    try:
        batch = engine.generate(["hi"], num_generations=1)
    finally:
        engine.close()

    input_ids = batch[F.INPUT_IDS]
    mask = batch[F.RESPONSE_MASK]
    with torch.no_grad():
        logits = model(input_ids=input_ids, attention_mask=batch[F.ATTENTION_MASK]).logits
    expected = gather_token_logprobs(logits, input_ids)

    assert mask.sum().item() > 0
    assert torch.allclose(
        batch[F.ROLLOUT_LOGPROBS][mask.bool()], expected[mask.bool()], atol=1e-5
    )


# =====================================================================
# 10. 后端契约：拿不到 logprob 必须失败，而不是填 0
# =====================================================================
class _NoLogprobBackend:
    name = "no-logprob"

    def generate_turn(self, prompt_ids, *, max_new_tokens, temperature, top_p):
        return TurnSample(token_ids=[5], text="x", token_logprobs=None)


def test_backend_without_logprobs_is_rejected():
    tok = CharTokenizer()
    engine = ToolAgentRolloutEngine(
        backend=_NoLogprobBackend(), tokenizer=tok, tools=[FakeTool()], max_turns=1
    )
    try:
        with pytest.raises(RuntimeError, match="INFRA|基础设施失败"):
            engine.generate(["x"], num_generations=1)
    finally:
        engine.close()


# =====================================================================
# 12. 端到端：真 PythonExecTool + 真 HTTP（假沙箱）
# =====================================================================
def _start_fake_sandbox() -> tuple[str, Any]:
    """在后台线程里跑一个只实现 ``POST /run_code`` 的沙箱。

    为什么要单独一个线程：引擎的 loop 也是后台线程，两边必须**同时**在跑
    （一边发请求、一边应答）。把它放进主线程的 loop 会与 ``engine.generate()``
    （同步阻塞）互相等死。
    """
    loop = asyncio.new_event_loop()
    holder: dict[str, Any] = {}
    ready = threading.Event()

    async def handle(request: web.Request) -> web.Response:
        payload = await request.json()
        code = payload.get("code", "")
        if "BOOM" in code:
            body = {
                "status": "Success",
                "message": "",
                "run_result": {
                    "status": "Finished",
                    "execution_time": 0.01,
                    "return_code": 1,
                    "stdout": "",
                    "stderr": "Traceback ...\nZeroDivisionError: division by zero\n",
                },
            }
        else:
            body = {
                "status": "Success",
                "message": "",
                "run_result": {
                    "status": "Finished",
                    "execution_time": 0.01,
                    "return_code": 0,
                    "stdout": "42\n",
                    "stderr": "",
                },
            }
        return web.json_response(body)

    def run() -> None:
        asyncio.set_event_loop(loop)
        app = web.Application()
        app.router.add_post("/run_code", handle)
        runner = web.AppRunner(app)
        holder["runner"] = runner
        loop.run_until_complete(runner.setup())
        site = web.TCPSite(runner, "127.0.0.1", 0)
        loop.run_until_complete(site.start())
        sockets = site._server.sockets  # type: ignore[union-attr]
        holder["port"] = int(sockets[0].getsockname()[1])
        ready.set()
        loop.run_forever()

    thread = threading.Thread(target=run, name="fake-sandbox", daemon=True)
    thread.start()
    ready.wait(timeout=5)

    def stop() -> None:
        asyncio.run_coroutine_threadsafe(
            holder["runner"].cleanup(), loop
        ).result(timeout=5)
        loop.call_soon_threadsafe(loop.stop)
        thread.join(timeout=5)

    return f"http://127.0.0.1:{holder['port']}", stop


def test_end_to_end_with_real_python_exec_tool():
    tok = CharTokenizer()
    code = "```python\nprint(6 * 7)\n```"
    url, stop = _start_fake_sandbox()
    tool = PythonExecTool({"sandbox_url": url, "run_timeout": 5})
    backend = ScriptedBackend(
        tok,
        lambda text, turn: code if turn == 0 else ANSWER,
    )
    engine = ToolAgentRolloutEngine(
        backend=backend, tokenizer=tok, tools=[tool], max_turns=3
    )
    try:
        batch = engine.generate(["6 * 7 是多少"], num_generations=1)
    finally:
        engine.close()
        stop()

    text = batch[F.RESPONSE_TEXTS][0]
    assert "42" in text                       # 工具输出真的回灌进轨迹了
    assert batch["tool_calls"] == [1.0]
    # 只有模型生成的 token 计入 loss：观测（含 "42"）一个都不算
    assert batch[F.RESPONSE_MASK].sum().item() == len(tok.encode(code)) + len(
        tok.encode(ANSWER)
    )


def test_tool_runtime_error_is_observed_not_infra():
    """代码自己报错是**训练信号**，不是基础设施故障 —— 轨迹必须继续。"""
    tok = CharTokenizer()
    url, stop = _start_fake_sandbox()
    tool = PythonExecTool({"sandbox_url": url, "run_timeout": 5})
    backend = ScriptedBackend(
        tok,
        lambda text, turn: "```python\nBOOM\n```" if turn == 0 else ANSWER,
    )
    engine = ToolAgentRolloutEngine(
        backend=backend, tokenizer=tok, tools=[tool], max_turns=3
    )
    try:
        batch = engine.generate(["故意报错"], num_generations=1)
    finally:
        engine.close()
        stop()

    text = batch[F.RESPONSE_TEXTS][0]
    assert "ZeroDivisionError" in text
    assert batch["tool_turns"] == [2.0]        # 报错之后模型仍然续写了
    assert batch.get_metrics()["tool/infra_rate"] == pytest.approx(0.0)


# =====================================================================
# 13. 配置形态：tools 走 registry.build
# =====================================================================
def test_tools_built_from_config_use_registry():
    class _Registered(BaseTool):
        def __init__(self, **kwargs: Any) -> None:
            super().__init__("python_exec", description="cfg-built")
            self.config = kwargs

        def get_openai_schema(self):
            return FakeTool().get_openai_schema()

        async def execute(self, instance_id, parameters, **kwargs):
            return ToolResult(text="cfg")

    from core.registry import register

    register("tool", "cfg_tool_probe")(_Registered)

    tok = CharTokenizer()
    engine = ToolAgentRolloutEngine(
        backend=ScriptedBackend(tok, lambda text, turn: ANSWER),
        tokenizer=tok,
        tools=[{"type": "cfg_tool_probe", "max_output_chars": 10}],
        code_tool="python_exec",
        max_turns=1,
        sandbox_url="http://example.invalid:8080",
    )
    try:
        assert isinstance(engine._tools["python_exec"], _Registered)
        assert engine._tools["python_exec"].config["sandbox_url"] == "http://example.invalid:8080"
    finally:
        engine.close()


# =====================================================================
# 12. 分词器返回值形态（真实 tokenizer 才暴露的 bug）
# =====================================================================
def test_encode_accepts_batch_encoding_like():
    """HF 的 ``BatchEncoding`` 不是 ``dict`` 子类（继承 UserDict）。

    旧写法 ``encoded["input_ids"] if isinstance(encoded, dict) else encoded``
    在真实分词器下会走进 else 分支，然后迭代到 key 字符串，报
    ``invalid literal for int() with base 10: 'input_ids'``。
    假分词器返回 dict，所以这条路径之前一直是绿的。
    """
    from collections import UserDict

    from models.tool_agent_rollout import _as_id_list

    class BatchEncodingLike(UserDict):
        @property
        def input_ids(self):
            return self.data["input_ids"]

    assert not isinstance(BatchEncodingLike({"input_ids": [1]}), dict)
    assert _as_id_list(BatchEncodingLike({"input_ids": [5, 6, 7]})) == [5, 6, 7]
    assert _as_id_list({"input_ids": [1, 2]}) == [1, 2]
    assert _as_id_list([3, 4]) == [3, 4]
    assert _as_id_list(torch.tensor([9, 8])) == [9, 8]


# =====================================================================
# 13. 批量 decode 路径（generate_turn_batch）
# =====================================================================
class BatchedScriptedBackend:
    """与 ScriptedBackend 相同的脚本逻辑，但实现批量接口。

    ``script(prompt_text, turn) -> str`` 逐条独立计算，所以「批量路径的输出
    必须与逐条路径逐位一致」可以被强断言 —— 这正是本组测试的核心。
    """

    name = "scripted-batched"

    def __init__(self, tokenizer: CharTokenizer, script, *, logprob: float = -0.25):
        self.tokenizer = tokenizer
        self.script = script
        self.logprob = logprob
        self.batch_sizes: list[int] = []

    def _one(self, prompt_ids, max_new_tokens: int) -> TurnSample:
        prompt_text = self.tokenizer.decode(prompt_ids)
        turn = max(prompt_text.count("<|assistant|>") - 1, 0)
        text = self.script(prompt_text, turn)
        ids = self.tokenizer.encode(text)[: int(max_new_tokens)]
        return TurnSample(
            token_ids=ids, text=text, token_logprobs=[self.logprob] * len(ids)
        )

    def generate_turn_batch(self, batch_prompt_ids, *, max_new_tokens, temperature, top_p):
        self.batch_sizes.append(len(batch_prompt_ids))
        return [self._one(p, max_new_tokens) for p in batch_prompt_ids]


def _run_engine(backend, *, num_generations: int = 2):
    tok = CharTokenizer()
    tool = FakeTool()
    engine = ToolAgentRolloutEngine(
        backend=backend,
        tokenizer=tok,
        tools=[tool],
        max_turns=4,
        max_total_tokens=4096,
        system_prompt=False,
    )
    try:
        batch = engine.generate(
            ["第一个问题", "第二个问题"],
            num_generations=num_generations,
            max_new_tokens=64,
        )
    finally:
        engine.close()
    return tok, batch


def test_batched_path_matches_serial_exactly():
    """批量编排与逐轨迹编排必须产出逐位一致的 batch。

    两条路径共用 _prepare_turn/_complete_turn，但批量侧多了左填充、
    逐行裁剪、组内同步 —— 任何一处写错都会在这里现形。
    """
    script = lambda text, turn: FENCE if turn == 0 else ANSWER  # noqa: E731
    _, batch_a = _run_engine(ScriptedBackend(CharTokenizer(), script))
    _, batch_b = _run_engine(BatchedScriptedBackend(CharTokenizer(), script))

    for key in (F.INPUT_IDS, F.RESPONSE_MASK, F.ROLLOUT_LOGPROBS):
        assert torch.equal(batch_a[key], batch_b[key]), key
    assert batch_a[F.RESPONSE_TEXTS] == batch_b[F.RESPONSE_TEXTS]
    assert batch_a["tool_turns"] == batch_b["tool_turns"]
    assert batch_a["tool_calls"] == batch_b["tool_calls"]


def test_batched_backend_receives_whole_group_per_turn():
    """一轮里所有活跃轨迹必须合并成一次 generate_turn_batch 调用。

    2 个 prompt × 2 代 = 4 条轨迹；两轮都用围栏/答案脚本 → 第 1 轮 4 条，
    第 2 轮仍是 4 条（都调了工具），随后全部自然结束。
    """
    script = lambda text, turn: FENCE if turn == 0 else ANSWER  # noqa: E731
    backend = BatchedScriptedBackend(CharTokenizer(), script)
    _run_engine(backend)
    assert backend.batch_sizes == [4, 4]


def test_batched_backend_shrinks_when_trajectories_finish():
    """提前自然结束的轨迹要退出后续轮的批量。"""
    # turn 0：第一个问题直接给答案，第二个问题调工具 → 第 2 轮只剩 2 条
    def script(text, turn):
        if "第一个" in text:
            return ANSWER
        return FENCE if turn == 0 else ANSWER

    backend = BatchedScriptedBackend(CharTokenizer(), script)
    _run_engine(backend)
    assert backend.batch_sizes == [4, 2]


def test_hf_turn_backend_batch_consistent_with_single():
    """HFTurnBackend 批量（含左填充）与单条（batch=1）结果逐位一致。

    用 greedy（temperature=0）保证确定性；两条 prompt 长度不同，
    强制发生真实的左填充。夹具的 position_ids 从 attention_mask 推导
    （与 HF generate 相同），否则填充行会位置错移 —— 这里顺带钉死该行为。
    """
    tok = CharTokenizer()
    model = _GreedyTinyLM(
        vocab_size=tok.vocab_size, d_model=32, nhead=2, n_layers=1, max_positions=256
    ).eval()
    backend = HFTurnBackend(model, tok, do_sample=False)

    prompt_a = tok.encode("<|user|>question one<|assistant|>")
    prompt_b = tok.encode("<|user|>question two which is longer<|assistant|>")

    batched = backend.generate_turn_batch(
        [prompt_a, prompt_b], max_new_tokens=8, temperature=0.0, top_p=1.0
    )
    single_a = backend.generate_turn(
        prompt_a, max_new_tokens=8, temperature=0.0, top_p=1.0
    )
    single_b = backend.generate_turn(
        prompt_b, max_new_tokens=8, temperature=0.0, top_p=1.0
    )

    assert batched[0].token_ids == single_a.token_ids
    assert batched[1].token_ids == single_b.token_ids
    assert batched[0].text == single_a.text
    for lp_batch, lp_single in zip(batched[0].token_logprobs, single_a.token_logprobs):
        assert lp_batch == pytest.approx(lp_single, abs=1e-5)
    for lp_batch, lp_single in zip(batched[1].token_logprobs, single_b.token_logprobs):
        assert lp_batch == pytest.approx(lp_single, abs=1e-5)


# =====================================================================
# 14. VllmTurnBackend：采样端 logprob 直接对齐，重算一步不再存在
# =====================================================================
class _FakeVllmGen:
    """duck-typed 的 VLLMGeneration。

    返回的 logprobs 形状与 vLLM ``logprobs=0`` 的契约一致：
    ``logprobs[i][j]`` 是长度 1 的候选列表（恰为采样 token 自己），
    ``logprob_token_ids[i][j]`` 是对应的候选 id。每个生成位置的 logprob
    固定为 ``-0.5 - j``，测试可以直接断言对齐。
    """

    logprobs = 0

    def __init__(self, completions: list[list[int]]) -> None:
        self.completions = completions
        self.calls: list[dict[str, Any]] = []
        self.model = object()   # 故意不等于 trainer 侧的 actor 模块
        self.synced = 0

    def generate(
        self,
        prompts: list[list[int]],
        num_generations: int,
        *,
        temperature: float | None = None,
        top_p: float | None = None,
        max_tokens: int | None = None,
    ):
        assert num_generations == 1
        self.calls.append(
            {
                "prompts": [list(p) for p in prompts],
                "num_generations": num_generations,
                "temperature": temperature,
                "top_p": top_p,
                "max_tokens": max_tokens,
            }
        )
        logprobs: list[list[list[float | None]]] = []
        token_ids: list[list[list[int]]] = []
        for seq in self.completions:
            logprobs.append([[float(-0.5 - j)] for j in range(len(seq))])
            token_ids.append([[t] for t in seq])
        return prompts, self.completions, logprobs, token_ids, None

    def sync_weights(self) -> None:
        self.synced += 1


def test_vllm_backend_trims_eos_and_aligns_logprobs():
    # vLLM 的 completion 包含结尾 EOS；HF 契约是在第一个 EOS 截断。
    # token 与 logprob 必须同步裁剪，保持逐位对齐。
    tok = CharTokenizer()
    gen = _FakeVllmGen([[50, 60, 1, 70]])  # 1 = eos，后面 70 应被丢弃
    backend = VllmTurnBackend(gen, tok)

    sample = backend.generate_turn(
        [10, 11], max_new_tokens=8, temperature=1.0, top_p=1.0
    )
    assert sample.token_ids == [50, 60]
    assert sample.token_logprobs == pytest.approx([-0.5, -1.5])
    assert sample.text == tok.decode([50, 60])
    assert gen.calls[0]["max_tokens"] == 8


def test_vllm_backend_batch_and_overrides_pass_through():
    tok = CharTokenizer()
    gen = _FakeVllmGen([[50, 1], [60, 61, 62]])
    backend = VllmTurnBackend(gen, tok)

    samples = backend.generate_turn_batch(
        [[10], [20, 21]], max_new_tokens=16, temperature=0.7, top_p=0.9
    )
    assert len(samples) == 2
    assert samples[0].token_ids == [50]
    assert samples[1].token_ids == [60, 61, 62]
    assert gen.calls[0]["num_generations"] == 1
    assert gen.calls[0]["temperature"] == pytest.approx(0.7)
    assert gen.calls[0]["top_p"] == pytest.approx(0.9)
    assert gen.calls[0]["max_tokens"] == 16
    # prompt 原样透传（token 级拼接原则：引擎给什么前缀就生成什么前缀的续写）
    assert gen.calls[0]["prompts"] == [[10], [20, 21]]


def test_vllm_backend_empty_and_immediate_eos():
    tok = CharTokenizer()
    gen = _FakeVllmGen([[1]])  # 一上来就 EOS → 空 TurnSample，不是 None
    backend = VllmTurnBackend(gen, tok)
    assert backend.generate_turn_batch(
        [], max_new_tokens=4, temperature=1.0, top_p=1.0
    ) == []
    sample = backend.generate_turn([10], max_new_tokens=4, temperature=1.0, top_p=1.0)
    assert sample.token_ids == []
    assert sample.token_logprobs == []
    assert sample.text == ""


def test_vllm_backend_rejects_logprobs_none():
    tok = CharTokenizer()
    gen = _FakeVllmGen([[50]])
    gen.logprobs = None
    with pytest.raises(ValueError, match="logprobs=0"):
        VllmTurnBackend(gen, tok)


def test_vllm_backend_sync_weights_updates_model_ref():
    tok = CharTokenizer()
    gen = _FakeVllmGen([[50]])
    backend = VllmTurnBackend(gen, tok)

    actor = object()  # 模拟 trainer 传入的（不同）actor 模块
    backend.sync_weights(actor)
    assert gen.model is actor
    assert gen.synced == 1


def test_engine_with_vllm_backend_logprobs_come_from_sampler():
    """端到端：ROLLOUT_LOGPROBS == 采样端返回值，没有重算介入。"""
    tok = CharTokenizer()
    gen = _FakeVllmGen([[50]])  # 无围栏 → 自然结束
    engine = ToolAgentRolloutEngine(
        backend=VllmTurnBackend(gen, tok),
        tokenizer=tok,
        tools=[FakeTool()],
        system_prompt="sys",
        max_turns=1,
        max_new_tokens=4,
        max_total_tokens=512,
    )
    try:
        batch = engine.generate(["hi"], num_generations=1)
    finally:
        engine.close()

    mask = batch[F.RESPONSE_MASK]
    assert mask.sum().item() == 1  # 恰好 1 个模型生成的 token
    lps = batch[F.ROLLOUT_LOGPROBS][mask.bool()]
    assert lps.tolist() == pytest.approx([-0.5])


def test_engine_backend_vllm_unavailable_gives_clear_error():
    from generation.import_utils import is_vllm_available

    if is_vllm_available():
        pytest.skip("本机装了 vllm，构造真引擎超出本测试范围")
    tok = CharTokenizer()
    model = TinyCausalLM(
        vocab_size=256, d_model=16, nhead=2, n_layers=1, max_positions=64
    )
    with pytest.raises(ImportError, match="backend='vllm' 需要 vllm"):
        ToolAgentRolloutEngine(
            backend="vllm",
            model=model,
            tokenizer=tok,
            tools=[FakeTool()],
            max_turns=1,
        )


# =====================================================================
# 15. 无工具模式：tools 不配置时退化为单轮纯文本引擎
# =====================================================================
def test_no_tool_mode_single_turn_plain_text():
    tok = CharTokenizer()
    backend = ScriptedBackend(tok, lambda text, turn: ANSWER)

    engine = ToolAgentRolloutEngine(
        backend=backend,
        tokenizer=tok,
        tools=None,
        code_tool=None,
        max_turns=4,
        max_total_tokens=4096,
    )
    try:
        batch = engine.generate(["1+1 等于几"], num_generations=2, max_new_tokens=64)
    finally:
        engine.close()

    assert len(batch) == 2
    # 没有工具说明注入：渲染出的 prompt 里没有 system 段，也没有工具名
    prompt_text = tok.decode(
        batch[F.INPUT_IDS][0][: batch[F.PROMPT_LENGTHS][0]]
    )
    assert "system" not in prompt_text and "sql_exec" not in prompt_text
    assert "<|user|>" in prompt_text
    # 第一轮纯文本 → 自然结束，response 全程被监督
    mask = batch[F.RESPONSE_MASK]
    assert (mask.sum(dim=1) > 0).all()
    lps = batch[F.ROLLOUT_LOGPROBS][mask.bool()]
    assert lps.tolist() == pytest.approx([-0.25] * mask.sum().item())


def test_no_tool_mode_rejects_tools_and_default_code_tool():
    tok = CharTokenizer()
    with pytest.raises(ValueError, match="不应配置 tools"):
        ToolAgentRolloutEngine(
            backend=ScriptedBackend(tok, lambda t, n: ANSWER),
            tokenizer=tok,
            tools=[FakeTool()],
            code_tool=None,
            max_turns=1,
        )
    # 默认 code_tool=python_exec 但没给工具 → 原有的显式报错仍在
    with pytest.raises(ValueError, match="不在已构建的工具里"):
        ToolAgentRolloutEngine(
            backend=ScriptedBackend(tok, lambda t, n: ANSWER),
            tokenizer=tok,
            tools=None,
            max_turns=1,
        )
