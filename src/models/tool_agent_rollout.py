"""多轮工具调用的 rollout 引擎（``rollout.type: tool_agent``）。

它解决的问题
------------
``HFRolloutEngine`` 是「一个 prompt 进、一段回答出」。
Agentic RL 需要的是：模型输出一段代码 → 沙箱执行 → 把输出塞回去 → 模型接着写，
直到它不再调用工具、或者撞上预算。一条轨迹里因此混着**两种 token**：

- 模型自己生成的（assistant 内容），要算 loss；
- 环境塞进去的（观测：工具输出 + chat 模板的分隔符），不能算 loss。

两者拼在同一个序列里。所以本模块唯一真正困难的地方不是「循环」，而是
**给每个 token 标对归属**（``response_mask``）并让 ``rollout_logprobs`` 与它逐位对齐。

三个结构决定
------------
1. **token 级拼接，不是「每轮把整段对话重新编码」。**
   每轮只把「新增的那段文本」编码后追加到序列尾部，下一轮直接拿
   ``prompt_ids + response_ids`` 去生成。这样模型生成时看到的序列与我们训练时
   写进 ``input_ids`` 的序列**逐 token 相同** —— 不存在「重编码后前缀变了，
   但之前记的 logprob 还是旧前缀下算的」这种静默不一致。
   代价是观测段必须靠 ``render(new) - render(old)`` 的文本差集来取；chat 模板
   是逐消息追加的，前缀稳定性成立（ChatML 尤其），不成立时记 metric 并降级。

2. **生成后端抽象成 ``TurnBackend``（token in → token out）。**
   不直接调 HF 的 ``generate``：多轮需要一个「给一段 id、还我
   这段 id 的续写」的窄接口。生产用 ``HFTurnBackend``，测试用脚本化后端，
   将来接 vLLM/sglang 只需再实现一个类，引擎代码一行不改
   （与 ``VllmRolloutEngine`` 委托 ``VLLMGeneration`` 是同一个套路）。

3. **轨迹内串行、轨迹间按轮同步 + 批量生成。**
   一条轨迹的第 n 轮依赖第 n-1 轮的观测，天然串行；但同一「轮」里所有活跃
   轨迹的生成请求可以合并成**一次** ``generate``（左填充批量解码）。这在
   eager PyTorch 上尤其重要：decode 每步上千个算子的 CPU 调度开销是墙钟的
   主导项（真机实测 bs=1 时 GPU 每步只忙 ~9ms、墙钟 ~170ms），而它不随
   batch 增长 —— 批量把这笔固定开销摊到 G 条轨迹上，吞吐近似线性扩展。
   工具调用在全组生成完成后并发执行（网络等待本来就该重叠）。
   后端没实现 ``generate_turn_batch`` 时（脚本后端）退回逐轨迹循环 + 生成锁；
   两条路径共用 ``_prepare_turn`` / ``_complete_turn``，不会漂移。

INFRA 的处置
------------
沙箱挂了不是模型的错。带 ``ToolStatus.INFRA`` 的轨迹既不进 reward 也不进 loss，
但如果只丢一行，``Batch`` 的「组必须是完整块」契约就破了（GRPO 的组内均值
会基于残缺的组算）。所以这里**丢整组**：一条轨迹的沙箱故障，代价是这一组
prompt 本轮不参与训练，而不是悄悄把一个零奖励样本混进基线。
"""

from __future__ import annotations

import asyncio
import logging
import re
import threading
import time
from dataclasses import dataclass, field
from typing import Any, Protocol, Sequence

import torch
from omegaconf import OmegaConf

from core import interfaces as F
from core.base_rollout import RolloutEngine
from core.base_tool import BaseTool, ToolResult, ToolStatus
from core.batch import Batch
from core.registry import build as build_component
from core.registry import register
from core.tensor_ops import gather_token_logprobs

__all__ = [
    "TurnSample",
    "TurnBackend",
    "HFTurnBackend",
    "FencedCodeParser",
    "ToolAgentRolloutEngine",
    "render_tool_system_prompt",
]

logger = logging.getLogger(__name__)


# =====================================================================
# 生成后端
# =====================================================================
@dataclass(frozen=True)
class TurnSample:
    """一轮生成的产物。

    ``token_logprobs`` 与 ``token_ids`` 必须等长，且是**这一轮**在
    ``prompt_ids`` 这个前缀下算出来的行为策略 logprob。为 None 表示后端拿不到
    —— 多轮里没有「稍后重算整条轨迹」的机会（重算要用最终的 input_ids，
    而那正是我们要拼的东西），所以引擎会直接报错而不是静默填 0。
    """

    token_ids: list[int] = field(default_factory=list)
    text: str = ""
    token_logprobs: list[float] | None = None


class TurnBackend(Protocol):
    """一轮生成。刻意做成 Protocol：假后端不必继承生产代码。"""

    name: str

    def generate_turn(
        self,
        prompt_ids: Sequence[int],
        *,
        max_new_tokens: int,
        temperature: float,
        top_p: float,
    ) -> TurnSample:
        """给定前缀 token ids，返回续写。"""


class HFTurnBackend:
    """本地 HF 模型：``generate`` 采样 + 对全序列重算 logprob。

    为什么重算而不是取 ``generate(scores=True)``：与 ``HFRolloutEngine`` 保持
    同一条原则 —— 采样时的 score 经过 temperature / top_p 变换，和策略的
    原始 logprob 不是一回事；而 PPO 的 ratio 必须用原始 logprob 算。
    """

    name = "hf-turn"

    def __init__(
        self,
        model: Any,
        tokenizer: Any,
        *,
        do_sample: bool = True,
        profile: bool = False,
    ) -> None:
        self._model = model
        self._tokenizer = tokenizer
        self._do_sample = bool(do_sample)
        # 分段计时（默认关，开销可忽略）。这两段在 agentic 下是完全不同的
        # 成本形态：generate 是「prefill + 逐 token decode」，重算是「对整条
        # 序列再跑一次 prefill」—— 后者是二次项，也是 sglang 唯一能真正省掉的
        # 那部分。不分开计，就看不出该不该上 sglang。
        self.profile = bool(profile)
        self.timings: list[dict[str, float]] = []

    # ------------------------------------------------------------------
    def generate_turn(
        self,
        prompt_ids: Sequence[int],
        *,
        max_new_tokens: int,
        temperature: float,
        top_p: float,
    ) -> TurnSample:
        """单条轨迹 = 批量为 1 的特例。

        刻意委托给 :meth:`generate_turn_batch` 而不是留一套独立实现：
        两条路径一旦分开，填充/裁剪/logprob 对齐迟早会漂移出只在一侧出现的
        bug。批量大小为 1 时不发生任何填充，结果与「无批量的朴素实现」逐位一致。
        """
        return self.generate_turn_batch(
            [list(prompt_ids)],
            max_new_tokens=max_new_tokens,
            temperature=temperature,
            top_p=top_p,
        )[0]

    def generate_turn_batch(
        self,
        batch_prompt_ids: Sequence[Sequence[int]],
        *,
        max_new_tokens: int,
        temperature: float,
        top_p: float,
    ) -> list[TurnSample]:
        """一批前缀（每条轨迹一个），**一次** ``generate`` 全部续写。

        为什么值得做成批量：eager PyTorch 的 decode 每步要发起上千个算子，
        真机上实测 bs=1 时 GPU 每步只忙 ~9ms、墙钟 ~170ms —— 差的部分全是
        CPU 侧的算子调度开销，而这笔开销**不随 batch 增长**（同一批 kernel
        算 B 份）。所以批量 decode 的吞吐近似线性扩展，是单卡上最便宜也
        最有效的 rollout 提速。

        实现三步：

        1. **左填充**到同一长度后调 ``model.generate``。位置 id 由
           ``attention_mask`` 推导（HF 标准行为），填充不改变真实 token
           看到的上下文。提前 EOS 的行由 HF 用 ``pad_token_id`` 补齐。
        2. 逐行取 ``[L:]`` 切片、在第一个 EOS 处截断 —— 得到干净的生成段。
           注意各行生成长度不同，后面的 logprob 重算必须按行取自己的区间。
        3. **右填充**批量重算 logprob：一次 forward 拿全组，
           ``gather_token_logprobs`` 的输出与 ``input_ids`` 逐位对齐，
           每行读 ``[len_i : len_i + gen_len_i)``。这里用右填充是因为
           forward 没有「自回归位置漂移」问题，右填充让区间计算最简单。
        """
        if not batch_prompt_ids:
            return []
        model = self._model
        if hasattr(model, "module"):        # DDP / DataParallel 包装
            model = model.module

        device = next(model.parameters()).device
        lens = [len(p) for p in batch_prompt_ids]
        if min(lens) == 0:
            raise ValueError("generate_turn_batch 收到空的 prompt_ids")
        batch_size = len(batch_prompt_ids)
        pad_len = max(lens)
        pad_id = self._tokenizer.pad_token_id
        if pad_id is None:
            pad_id = self._tokenizer.eos_token_id
        eos_id = self._tokenizer.eos_token_id

        # ---- 1. 左填充 + 批量生成 --------------------------------------
        input_ids = torch.full(
            (batch_size, pad_len), int(pad_id), dtype=torch.long, device=device
        )
        attention_mask = torch.zeros(
            (batch_size, pad_len), dtype=torch.long, device=device
        )
        for i, (ids, length) in enumerate(zip(batch_prompt_ids, lens)):
            input_ids[i, pad_len - length:] = torch.as_tensor(
                list(ids), dtype=torch.long, device=device
            )
            attention_mask[i, pad_len - length:] = 1

        t0 = time.perf_counter()
        with torch.no_grad():
            seqs = model.generate(
                input_ids=input_ids,
                attention_mask=attention_mask,
                max_new_tokens=int(max_new_tokens),
                do_sample=bool(self._do_sample and temperature > 0),
                temperature=max(float(temperature), 1e-5),
                top_p=float(top_p),
                pad_token_id=pad_id,
                eos_token_id=eos_id,
            )
        t_gen = time.perf_counter()

        # ---- 2. 逐行取生成段 -------------------------------------------
        gen_rows: list[list[int]] = []
        for i in range(batch_size):
            row = _trim_at_eos(seqs[i, pad_len:], eos_id)
            gen_rows.append([int(t) for t in row])

        texts = [
            (
                self._tokenizer.decode(
                    torch.as_tensor(row), skip_special_tokens=True
                )
                if row
                else ""
            )
            for row in gen_rows
        ]

        # ---- 3. 右填充批量重算 logprob ----------------------------------
        logprob_rows: list[list[float] | None] = [None] * batch_size
        nonempty = [i for i, row in enumerate(gen_rows) if row]
        t_end = t_gen
        if nonempty:
            rows, starts, lengths = [], [], []
            for i in nonempty:
                full = list(batch_prompt_ids[i]) + gen_rows[i]
                rows.append(full)
                starts.append(len(batch_prompt_ids[i]))
                lengths.append(len(gen_rows[i]))
            max_len = max(len(r) for r in rows)
            full_ids = torch.full(
                (len(rows), max_len), int(pad_id), dtype=torch.long, device=device
            )
            full_mask = torch.zeros(
                (len(rows), max_len), dtype=torch.long, device=device
            )
            for j, r in enumerate(rows):
                full_ids[j, : len(r)] = torch.as_tensor(r, dtype=torch.long, device=device)
                full_mask[j, : len(r)] = 1
            with torch.no_grad():
                outputs = model(input_ids=full_ids, attention_mask=full_mask)
                logprobs = gather_token_logprobs(outputs.logits, full_ids)
            t_end = time.perf_counter()
            for j, (start, length) in enumerate(zip(starts, lengths)):
                logprob_rows[nonempty[j]] = [
                    float(x) for x in logprobs[j, start : start + length]
                ]

        if self.profile:
            self.timings.append(
                {
                    "prompt_tokens": float(max(lens)),
                    "new_tokens": float(sum(len(r) for r in gen_rows)),
                    "generate_ms": (t_gen - t0) * 1000.0,
                    "logprob_ms": (t_end - t_gen) * 1000.0,
                    "batch": float(batch_size),
                }
            )

        return [
            TurnSample(
                token_ids=row,
                text=text,
                token_logprobs=lp if lp is not None else [],
            )
            for row, text, lp in zip(gen_rows, texts, logprob_rows)
        ]


def _as_id_list(encoded: Any) -> list[int]:
    """把 ``tokenizer(...)`` 的返回值统一成 ``list[int]``。

    三种形态都要认：HF 的 ``BatchEncoding``、普通 ``dict``、裸 list。
    注意 ``BatchEncoding`` **不是** ``dict`` 的子类（它继承 ``UserDict``），
    所以 ``isinstance(x, dict)`` 会落空 —— 那时继续迭代拿到的是 key 字符串，
    报错是 ``invalid literal for int() with base 10: 'input_ids'``，完全指不到
    真正原因。测试里的假分词器返回 dict，因此这条路径曾经一直是绿的，
    换真实 tokenizer 才会当场炸。
    """
    if isinstance(encoded, dict):
        ids: Any = encoded["input_ids"]
    elif hasattr(encoded, "input_ids"):
        ids = encoded.input_ids
    elif isinstance(encoded, (list, tuple, torch.Tensor)):
        ids = encoded
    else:  # pragma: no cover - 防御性分支
        raise TypeError(f"无法从 {type(encoded).__name__} 取出 input_ids")
    if isinstance(ids, torch.Tensor):
        ids = ids.tolist()
    return [int(t) for t in ids]


def _trim_at_eos(row: torch.Tensor, eos_id: int | None) -> torch.Tensor:
    if eos_id is None or row.numel() == 0:
        return row
    hits = (row == int(eos_id)).nonzero(as_tuple=False)
    return row[: int(hits[0])] if hits.numel() else row


# =====================================================================
# 解析：模型文本 → 一次工具调用
# =====================================================================
class FencedCodeParser:
    """围栏风格的工具调用解析（MVP 不做 function calling）。

    为什么先用围栏而不是 OpenAI function calling：0.6B 级别的模型把 JSON
    参数写对的比例明显低于写一段代码；而围栏格式的失败模式是「没有围栏」，
    那是**自然结束**，正好对应我们要的终止条件。等模型够大再换解析器，
    引擎侧不用动（换的是这个类）。
    """

    _PATTERN = re.compile(
        r"```[ \t]*(?P<lang>[A-Za-z0-9_+-]*)[ \t]*\r?\n(?P<body>.*?)```",
        re.DOTALL,
    )

    def __init__(
        self,
        tool_name: str = "python_exec",
        languages: Sequence[str] = ("python", "py", ""),
        parameter: str = "code",
    ) -> None:
        self.tool_name = tool_name
        self.languages = {str(x).lower() for x in languages}
        self.parameter = parameter

    def parse(self, text: str) -> tuple[str, dict[str, Any]] | None:
        """返回 ``(tool_name, parameters)``；没有可执行代码时返回 None。"""
        if not text:
            return None
        match = self._PATTERN.search(text)
        if match is None:
            return None
        lang = (match.group("lang") or "").lower()
        if self.languages and lang not in self.languages:
            return None
        body = match.group("body")
        if not body.strip():
            return None
        return self.tool_name, {self.parameter: body}


# =====================================================================
# 单条轨迹的累积状态
# =====================================================================
@dataclass
class Trajectory:
    """一条轨迹的 token 流。三个列表等长，索引即序列位置（相对 response 起点）。"""

    prompt_text: str
    group: int
    instance_id: str

    prompt_ids: list[int] = field(default_factory=list)
    response_ids: list[int] = field(default_factory=list)
    response_mask: list[int] = field(default_factory=list)
    logprobs: list[float] = field(default_factory=list)

    response_text: str = ""
    turns: int = 0
    tool_calls: int = 0
    tool_seconds: float = 0.0
    status: ToolStatus = ToolStatus.OK
    truncated: bool = False
    finished_naturally: bool = False
    prefix_mismatch: bool = False

    #: 上一轮渲染出的完整文本，用来做「文本差集」取观测段
    _rendered: str | None = None
    _last_text: str = ""
    #: 对话消息列表（批量编排把循环从「局部变量」搬到轨迹上，
    #: 因为按轮同步后不再有单一协程拥有整条轨迹的生命周期）
    _messages: list[dict[str, str]] = field(default_factory=list)
    #: 本轮的生成预算（组内批量生成用最大预算，逐行按自己的预算裁剪）
    _budget: int = 0

    @property
    def usable(self) -> bool:
        return self.status is not ToolStatus.INFRA

    def append_generated(self, ids: Sequence[int], logprobs: Sequence[float]) -> None:
        if len(ids) != len(logprobs):
            raise ValueError(
                f"生成 {len(ids)} 个 token 但给了 {len(logprobs)} 个 logprob；"
                f"两者必须逐位对齐，否则 ratio 会错位。"
            )
        self.response_ids.extend(int(t) for t in ids)
        self.response_mask.extend([1] * len(ids))
        self.logprobs.extend(float(x) for x in logprobs)

    def append_observation(self, ids: Sequence[int]) -> None:
        """环境 token：进序列、进 attention，但**不进 loss**，也没有 logprob。"""
        self.response_ids.extend(int(t) for t in ids)
        self.response_mask.extend([0] * len(ids))
        self.logprobs.extend([0.0] * len(ids))

    def finish(self, status: ToolStatus | None = None) -> "Trajectory":
        if status is not None:
            self.status = status
        return self


# =====================================================================
# 引擎
# =====================================================================
@register("rollout", "tool_agent")
class ToolAgentRolloutEngine(RolloutEngine):
    """多轮工具调用 rollout。

    配置形态（``configs/rl/tool_agent.yaml``）::

        rollout:
          type: tool_agent
          num_generations: 4
          max_new_tokens: 256
          max_turns: 4
          max_total_tokens: 2048
          max_tool_seconds: 30
          code_tool: python_exec
          tools:
            - type: python_exec
              sandbox_url: http://127.0.0.1:8080
              run_timeout: 10

    ``sandbox_url`` 也可以写在 ``rollout.sandbox_url``，工具配置里没写时兜底用
    它 —— 一台机器换地址时只改一处。
    """

    def __init__(
        self,
        model: Any = None,
        tokenizer: Any = None,
        *,
        tools: Sequence[Any] | None = None,
        backend: TurnBackend | None = None,
        parser: FencedCodeParser | None = None,
        code_tool: str = "python_exec",
        system_prompt: str | bool | None = None,
        observation_role: str = "tool",
        max_turns: int = 4,
        max_total_tokens: int = 2048,
        max_tool_seconds: float = 30.0,
        min_new_tokens: int = 8,
        sandbox_url: str | None = None,
        tool_role_probe: bool = True,
        do_sample: bool = True,
        recompute_logprobs: bool | None = None,
        num_generations: int = 1,
        max_new_tokens: int = 256,
        temperature: float = 1.0,
        top_p: float = 1.0,
    ) -> None:
        super().__init__(
            num_generations=num_generations,
            max_new_tokens=max_new_tokens,
            temperature=temperature,
            top_p=top_p,
        )
        if max_turns < 1:
            raise ValueError(f"max_turns 必须 >= 1，收到 {max_turns}")
        if max_total_tokens < 1:
            raise ValueError(f"max_total_tokens 必须 >= 1，收到 {max_total_tokens}")

        self.tokenizer = tokenizer
        self.max_turns = int(max_turns)
        if recompute_logprobs is False:
            # 这个键来自 model/*.yaml 的 rollout 段（hf 引擎用）。多轮场景下
            # 「从 generate 的 scores 里取 logprob」根本不可用：scores 经过
            # temperature / top_p 变换，而且跨轮拼接时每一轮的前缀都不同。
            logger.warning(
                "recompute_logprobs=False 被忽略：tool_agent 固定对每轮重算 logprob。"
            )
        self.max_total_tokens = int(max_total_tokens)
        self.max_tool_seconds = float(max_tool_seconds)
        self.min_new_tokens = int(min_new_tokens)
        self.code_tool = str(code_tool)
        self.observation_role = str(observation_role)

        self._tools = self._build_tools(tools, sandbox_url=sandbox_url)
        if self.code_tool not in self._tools:
            raise ValueError(
                f"code_tool={self.code_tool!r} 不在已构建的工具里 "
                f"{sorted(self._tools)}。检查 rollout.tools 配置。"
            )
        self.parser = parser or FencedCodeParser(tool_name=self.code_tool)

        if backend is None:
            if model is None or tokenizer is None:
                raise ValueError(
                    "构造 ToolAgentRolloutEngine 需要 backend，或 model + tokenizer "
                    "（用于默认的 HFTurnBackend）。测试里请显式传一个假 backend。"
                )
            backend = HFTurnBackend(model, tokenizer, do_sample=do_sample)
        self._backend = backend

        self._system_messages: list[dict[str, str]] = []
        if system_prompt is False:
            text = ""          # 显式关掉 system prompt（对比实验用）
        elif isinstance(system_prompt, str):
            text = system_prompt
        else:
            text = render_tool_system_prompt(self._tools.values())
        if text:
            self._system_messages = [{"role": "system", "content": text}]

        self._tool_role_supported = self._probe_tool_role() if tool_role_probe else True
        self._loop: asyncio.AbstractEventLoop | None = None
        self._loop_thread: threading.Thread | None = None
        self._last: dict[str, float] = {}

        logger.info(
            "tool_agent rollout：tools=%s, max_turns=%d, max_total_tokens=%d, backend=%s",
            sorted(self._tools),
            self.max_turns,
            self.max_total_tokens,
            getattr(backend, "name", type(backend).__name__),
        )

    # ==================================================================
    # 构造
    # ==================================================================
    @staticmethod
    def _build_tools(
        tools: Sequence[Any] | None, *, sandbox_url: str | None
    ) -> dict[str, BaseTool]:
        out: dict[str, BaseTool] = {}
        for node in tools or ():
            if isinstance(node, BaseTool):
                out[node.name] = node
                continue
            # 配置里的节点是 DictConfig（来自 YAML），先落成普通 dict 才能注入
            # sandbox_url 兜底值 —— 直接改 DictConfig 会污染全局配置。
            cfg = (
                OmegaConf.to_container(node, resolve=True)
                if OmegaConf.is_config(node)
                else dict(node)
            )
            if sandbox_url and "sandbox_url" not in cfg:
                cfg["sandbox_url"] = sandbox_url
            tool = build_component("tool", cfg)
            out[tool.name] = tool
        return out

    def _probe_tool_role(self) -> bool:
        """探测 chat 模板是否接受 ``role="tool"``。

        在第一条轨迹之前探一次，而不是等第一轮工具调用之后才发现 —— 那时候
        已经花掉一次生成了，而且失败的形态是「整步抛异常」。不支持时退化成
        ``role="user"`` + ``Observation:`` 前缀，所有工具消息统一改法，
        所以渲染结果对每条轨迹都是确定的。
        """
        probe = [
            {"role": "user", "content": "ping"},
            {"role": "assistant", "content": "pong"},
            {"role": "tool", "content": "ok"},
        ]
        try:
            self.tokenizer.apply_chat_template(
                probe, tokenize=False, add_generation_prompt=True
            )
            return True
        except Exception as exc:  # pragma: no cover - 取决于具体模板
            logger.warning(
                "chat 模板不接受 role='tool'（%r），工具观测改用 role='user' + "
                "'Observation:' 前缀。要避免这条降级，换一个支持 tool 角色的模板"
                "（Qwen2.5 / Hermes 都支持）。",
                exc,
            )
            return False

    # ==================================================================
    # 渲染与分词
    # ==================================================================
    def _render(self, messages: list[dict[str, str]]) -> str:
        if not self._tool_role_supported:
            messages = [self._degrade_message(m) for m in messages]
        return self.tokenizer.apply_chat_template(
            messages, tokenize=False, add_generation_prompt=True
        )

    def _degrade_message(self, message: dict[str, str]) -> dict[str, str]:
        if message["role"] != "tool":
            return message
        return {
            "role": "user",
            "content": f"Observation:\n{message['content']}",
        }

    def _encode(self, text: str) -> list[int]:
        if not text:
            return []
        return _as_id_list(self.tokenizer(text, add_special_tokens=False))

    def _observation_tail(
        self, delta: str, last_text: str, traj: Trajectory
    ) -> str:
        """从「本轮渲染增量」里剥掉上一轮已经算过 loss 的正文，只留观测。

        ChatML 的增量长这样::

            ```python\\n1+1\\n```            ← 模型刚生成的（已记 mask=1）
            <|im_end|>\\n<|im_start|>tool    ← 模板尾巴（观测，mask=0）
            {tool output}
            <|im_end|>\\n<|im_start|>assistant

        正文字符串必须逐字出现在增量开头，前缀稳定才成立。不成立时（模板改写
        了用户内容，例如自动 trim / 加前缀）退化为「丢掉正文之前的部分」，
        并且记一个 warning —— 这种降级只影响上下文质量，不影响 token 归属的
        自洽性（下一轮的 prefix 仍然是我们自己拼出来的那串 id）。
        """
        if not last_text:
            return delta
        if delta.startswith(last_text):
            return delta[len(last_text):]
        position = delta.find(last_text)
        if position >= 0:
            logger.warning(
                "chat 模板在本轮正文前插入了 %d 个字符（轨迹 %s）；"
                "这部分只能丢弃，否则观测段会与生成序列错位。",
                position, traj.instance_id,
            )
            return delta[position + len(last_text):]
        logger.warning(
            "chat 模板改写了 assistant 正文（轨迹 %s），整段增量按观测处理。",
            traj.instance_id,
        )
        return delta

    # ==================================================================
    # 对外接口
    # ==================================================================
    def generate(
        self,
        prompts: list[str | dict],
        *,
        num_generations: int | None = None,
        max_new_tokens: int | None = None,
        temperature: float | None = None,
        top_p: float | None = None,
        **gen_kwargs: Any,
    ) -> Batch:
        params = self.resolve(
            num_generations=num_generations,
            max_new_tokens=max_new_tokens,
            temperature=temperature,
            top_p=top_p,
        )
        n = params["num_generations"]
        if not prompts:
            raise ValueError("generate 收到空的 prompt 列表")

        # 结构化 prompt 记录（normalize_prompt_only 的产出）取最后一条 user 的
        # 文本当 prompt_text —— 多轮工具调用的完整 messages 接入是后续工作，
        # v1 与 offline 侧 _row_texts 的取舍一致（有损，可接受）。
        texts = [p if isinstance(p, str) else str(p["text"]) for p in prompts]

        jobs = [
            Trajectory(
                prompt_text=text,
                group=g,
                instance_id=f"{g}/{k}",
            )
            for g, text in enumerate(texts)
            for k in range(n)
        ]

        t0 = time.perf_counter()
        trajectories = self._submit(self._arun(jobs, params))
        wall = time.perf_counter() - t0

        batch = self._assemble(prompts, trajectories, n=n)
        self._record_metrics(trajectories, batch, wall, n=n)
        return batch

    # ==================================================================
    # 并发编排
    # ==================================================================
    async def _arun(
        self, jobs: list[Trajectory], params: dict[str, Any]
    ) -> list[Trajectory]:
        # 后端支持批量生成时走「按轮同步」的批量编排：一轮里所有活跃轨迹
        # 合并成一次 generate。脚本后端（只有 generate_turn）退回逐轨迹循环。
        if hasattr(self._backend, "generate_turn_batch"):
            return await self._arun_batched(jobs, params)
        return await self._arun_serial(jobs, params)

    async def _arun_serial(
        self, jobs: list[Trajectory], params: dict[str, Any]
    ) -> list[Trajectory]:
        # 生成锁是**引擎级**的：GPU 同一时刻只能跑一个 batch，而且并发
        # model.generate 会成倍吃显存。工具调用不持锁 —— 网络等待期间别的
        # 轨迹可以继续生成，这才是这条链路的真实并行收益。
        gen_lock = asyncio.Lock()
        results = await asyncio.gather(
            *[self._run_one(job, params, gen_lock) for job in jobs],
            return_exceptions=True,
        )
        out: list[Trajectory] = []
        for job, result in zip(jobs, results):
            if isinstance(result, BaseException):
                # _run_one 自己兜异常；走到这里说明是编排层的 bug 或 CancelledError。
                logger.exception(
                    "tool_agent 轨迹 %s 异常退出，按基础设施失败丢弃", job.instance_id,
                    exc_info=result,
                )
                job.finish(ToolStatus.INFRA)
                out.append(job)
            else:
                out.append(result)
        return out

    async def _arun_batched(
        self, jobs: list[Trajectory], params: dict[str, Any]
    ) -> list[Trajectory]:
        """按轮同步的批量编排。

        与逐轨迹循环的分工：轨迹内仍然是串行的（第 n 轮依赖第 n-1 轮的观测），
        但「轮」是全组对齐的 —— 一轮之内先**一次**批量生成，再并发执行所有
        轨迹的工具调用。对 eager PyTorch 这是质的差别：decode 的墙钟由 CPU
        算子调度主导且不随 batch 增长，批量把这笔固定开销摊到 G 条轨迹上。

        三条纪律：

        - **逐轨迹异常隔离**：准备/收尾阶段的单轨迹异常只标记该轨迹 INFRA，
          不牵连同批的其他轨迹（工具挂了不该烧掉整组）。
        - **批量调用失败 = 全批 INFRA**：后端炸了说明基础设施有问题，
          与逐轨迹路径的语义一致。
        - **预算逐行裁剪**：批量生成用组内最大预算；预算小的轨迹把超出
          的尾部裁掉（这些 token 不会被训练，也不会进上下文）。
        """
        tool = self._tools[self.code_tool]
        active: list[Trajectory] = []
        for job in jobs:
            job._messages = [
                *self._system_messages,
                {"role": "user", "content": job.prompt_text},
            ]
            try:
                await tool.create(job.instance_id)
                active.append(job)
            except Exception as exc:
                logger.exception(
                    "工具 create 失败（轨迹 %s）：%r", job.instance_id, exc
                )
                job.finish(ToolStatus.INFRA)

        try:
            for _turn in range(self.max_turns):
                if not active:
                    break
                batch_reqs: list[Trajectory] = []
                for traj in list(active):
                    try:
                        if self._prepare_turn(traj, params):
                            batch_reqs.append(traj)
                    except Exception as exc:
                        logger.exception(
                            "轨迹 %s 准备第 %d 轮失败（%r），按基础设施失败丢弃",
                            traj.instance_id, _turn, exc,
                        )
                        traj.status = ToolStatus.INFRA
                        active.remove(traj)
                if not batch_reqs:
                    break

                max_budget = max(traj._budget for traj in batch_reqs)
                samples: list[TurnSample]
                try:
                    samples = await asyncio.to_thread(
                        self._backend.generate_turn_batch,
                        [traj.prompt_ids + traj.response_ids for traj in batch_reqs],
                        max_new_tokens=max_budget,
                        temperature=float(params["temperature"]),
                        top_p=float(params["top_p"]),
                    )
                except asyncio.CancelledError:
                    raise
                except Exception as exc:
                    logger.exception(
                        "批量生成失败（%d 条轨迹），按基础设施失败丢弃：%r",
                        len(batch_reqs), exc,
                    )
                    for traj in batch_reqs:
                        traj.status = ToolStatus.INFRA
                    break
                if len(samples) != len(batch_reqs):
                    raise RuntimeError(
                        f"后端 {getattr(self._backend, 'name', '?')} 的 "
                        f"generate_turn_batch 返回 {len(samples)} 条，"
                        f"请求 {len(batch_reqs)} 条 —— 违反契约。"
                    )

                outcomes = await asyncio.gather(
                    *[
                        self._complete_turn(traj, sample)
                        for traj, sample in zip(batch_reqs, samples)
                    ],
                    return_exceptions=True,
                )
                still: list[Trajectory] = []
                for traj, outcome in zip(batch_reqs, outcomes):
                    if isinstance(outcome, BaseException):
                        logger.exception(
                            "轨迹 %s 完成轮次时异常退出，按基础设施失败丢弃",
                            traj.instance_id, exc_info=outcome,
                        )
                        traj.status = ToolStatus.INFRA
                    elif outcome:
                        still.append(traj)
                active = still

            # 循环走完仍活跃的轨迹：还想继续但没轮次了 → 截断
            for traj in active:
                if traj.usable and not traj.finished_naturally and not traj.truncated:
                    traj.truncated = True
        finally:
            for job in jobs:
                try:
                    await tool.release(job.instance_id)
                except Exception as exc:  # pragma: no cover
                    logger.warning(
                        "工具 release 失败（轨迹 %s）：%r", job.instance_id, exc
                    )

        return [self._finalize_traj(job) for job in jobs]

    def _prepare_turn(self, traj: Trajectory, params: dict[str, Any]) -> bool:
        """渲染本轮增量、追加观测、算预算。返回 False = 本轮不生成（轨迹终止）。"""
        messages = traj._messages
        first_turn = traj._rendered is None
        rendered = self._render(messages)
        if first_turn:
            delta = rendered
        elif rendered.startswith(traj._rendered):
            delta = rendered[len(traj._rendered):]
        else:
            # 模板不是逐消息追加的（极罕见）→ 无法安全地取差集。
            # 继续拼会让观测段的 token 与「模型实际看到的」错位，
            # 这个错误是静默的，所以宁可提前结束这条轨迹。
            traj.prefix_mismatch = True
            logger.warning(
                "chat 模板渲染不满足前缀稳定性（轨迹 %s），提前结束；"
                "该轨迹的观测段无法与生成序列对齐。",
                traj.instance_id,
            )
            return False
        traj._rendered = rendered

        if first_turn:
            traj.prompt_ids = self._encode(delta)
            pending_obs: list[int] = []
        else:
            # 第二轮起的增量 = 上一轮 assistant 正文 + 模板尾巴（工具消息、
            # 下一轮 assistant 头）。正文已经作为生成 token 记过账了，
            # 这里只把**尾巴**当观测追加 —— 否则正文会被重复计入且标成 0。
            tail = self._observation_tail(delta, traj._last_text, traj)
            pending_obs = self._encode(tail)

        # 预算：总长不得超过 max_total_tokens（prompt 也算进去）。
        # 检查放在**追加观测之前**：一段没有被后续生成回应的观测既浪费
        # 上下文，又会让「截断」这件事发生在半个回合上。
        used = len(traj.prompt_ids) + len(traj.response_ids) + len(pending_obs)
        remaining = self.max_total_tokens - used
        if remaining < self.min_new_tokens:
            traj.truncated = True
            return False
        if pending_obs:
            traj.append_observation(pending_obs)

        traj._budget = min(int(params["max_new_tokens"]), remaining)
        return True

    async def _complete_turn(
        self, traj: Trajectory, sample: TurnSample
    ) -> bool:
        """一轮生成之后的收尾。返回 True = 轨迹要继续下一轮。**不抛异常**。"""
        try:
            if sample.token_logprobs is None:
                raise RuntimeError(
                    f"后端 {getattr(self._backend, 'name', '?')} 没有返回 "
                    f"token_logprobs。多轮轨迹无法事后重算（要拼的正是最终 "
                    f"input_ids），所以这里必须失败而不是填 0。"
                )
            budget = traj._budget
            gen_ids = list(sample.token_ids)[:budget]
            gen_lps = list(sample.token_logprobs)[:budget]
            if len(sample.token_ids) > budget:
                # 组内最大预算多生成的尾部：不进训练也不进上下文。
                # 解码用截断后的 ids，保证文本与 token 流一致。
                text = self.tokenizer.decode(
                    gen_ids, skip_special_tokens=True
                ) if gen_ids else ""
            else:
                text = sample.text

            traj.append_generated(gen_ids, gen_lps)
            traj.turns += 1
            traj._messages.append({"role": "assistant", "content": text})
            traj._last_text = text
            traj.response_text += text

            call = self.parser.parse(text)
            if call is None:
                traj.finished_naturally = True
                return False

            name, parameters = call
            result = await self._execute(name, traj, parameters)
            traj.tool_calls += 1
            traj._messages.append(
                {"role": self.observation_role, "content": result.text}
            )
            traj.response_text += "\n" + result.text
            if result.status is ToolStatus.INFRA:
                traj.status = ToolStatus.INFRA
                return False
            return True
        except asyncio.CancelledError:
            raise
        except Exception as exc:
            logger.exception(
                "轨迹 %s 完成轮次异常（%r），按基础设施失败丢弃", traj.instance_id, exc
            )
            traj.status = ToolStatus.INFRA
            return False

    def _finalize_traj(self, traj: Trajectory) -> Trajectory:
        if traj.usable and not traj.prompt_ids:
            # 连第一轮都没跑成（渲染/编码失败）
            traj.status = ToolStatus.INFRA
        return traj

    async def _run_one(
        self,
        traj: Trajectory,
        params: dict[str, Any],
        gen_lock: asyncio.Lock,
    ) -> Trajectory:
        """一条轨迹的多轮循环（脚本后端的降级路径）。**不抛异常**（除了 CancelledError）。

        逻辑与批量路径共用：``_prepare_turn`` / ``_complete_turn`` 是同一份实现，
        这里只是把「批量调用」换成「单条调用 + 生成锁」。
        """
        tool = self._tools[self.code_tool]
        traj._messages = [
            *self._system_messages,
            {"role": "user", "content": traj.prompt_text},
        ]

        try:
            await tool.create(traj.instance_id)
            for _ in range(self.max_turns):
                if not self._prepare_turn(traj, params):
                    break
                prefix = traj.prompt_ids + traj.response_ids
                async with gen_lock:
                    sample = await asyncio.to_thread(
                        self._backend.generate_turn,
                        prefix,
                        max_new_tokens=traj._budget,
                        temperature=float(params["temperature"]),
                        top_p=float(params["top_p"]),
                    )
                if not await self._complete_turn(traj, sample):
                    break

            # 循环正常走完 max_turns 仍想继续 → 记截断
            if not traj.finished_naturally and not traj.truncated and traj.usable:
                if traj.turns >= self.max_turns:
                    traj.truncated = True
        except asyncio.CancelledError:
            raise
        except Exception as exc:  # pragma: no cover - 防御性
            logger.exception(
                "轨迹 %s 在循环中异常（%r），按基础设施失败丢弃", traj.instance_id, exc
            )
            traj.status = ToolStatus.INFRA
        finally:
            try:
                await tool.release(traj.instance_id)
            except Exception as exc:  # pragma: no cover
                logger.warning("工具 release 失败（轨迹 %s）：%r", traj.instance_id, exc)

        return self._finalize_traj(traj)

    async def _execute(
        self, name: str, traj: Trajectory, parameters: dict[str, Any]
    ) -> ToolResult:
        tool = self._tools.get(name)
        if tool is None:
            return ToolResult(
                text=f"Error: unknown tool {name!r}",
                status=ToolStatus.BAD_PARAMS,
            )
        t0 = time.perf_counter()
        try:
            result = await asyncio.wait_for(
                tool.execute(traj.instance_id, parameters),
                timeout=self.max_tool_seconds,
            )
        except asyncio.TimeoutError:
            # 工具没在预算内返回：归因给模型（它写了死循环），不是基础设施故障。
            # 真正的沙箱超时由 client 的 run_timeout 更早触发，这里是兜底。
            traj.tool_seconds += time.perf_counter() - t0
            return ToolResult(
                text=f"Error: tool call exceeded the {self.max_tool_seconds:.0f}s budget",
                status=ToolStatus.TIMEOUT,
                metrics={"budget_timeout": 1.0},
            )
        except Exception as exc:  # 工具契约要求不抛，兜一层防止编排被炸
            traj.tool_seconds += time.perf_counter() - t0
            logger.exception("工具 %s 抛异常（违反 execute 不抛异常的契约）", name)
            return ToolResult(text=f"Error: {exc!r}", status=ToolStatus.INFRA)
        traj.tool_seconds += time.perf_counter() - t0
        return result

    # ==================================================================
    # 组装 Batch
    # ==================================================================
    def _assemble(
        self, prompts: list[str], trajectories: list[Trajectory], *, n: int
    ) -> Batch:
        kept: list[Trajectory] = []
        dropped_groups: list[int] = []
        for g in range(len(prompts)):
            group = [t for t in trajectories if t.group == g]
            if any(not t.usable for t in group):
                dropped_groups.append(g)
                continue
            kept.extend(group)

        if not kept:
            raise RuntimeError(
                "所有轨迹都因基础设施失败（ToolStatus.INFRA）被丢弃，本步无法继续。\n"
                "检查沙箱是否可达：curl -sS <sandbox_url>/health；"
                "以及 rollout.tools 里的 sandbox_url / token 是否配错。\n"
                "把 INFRA 折成 reward=0 会让策略学会「别调工具」，所以这里选择报错。"
            )
        if dropped_groups:
            logger.warning(
                "丢弃 %d/%d 组轨迹（%s）：组内有工具调用遭遇基础设施失败。",
                len(dropped_groups), len(prompts), dropped_groups,
            )

        pad_id = self.tokenizer.pad_token_id
        if pad_id is None:
            pad_id = self.tokenizer.eos_token_id
        if pad_id is None:
            pad_id = 0

        batch = Batch.from_rollout(
            [torch.as_tensor(t.prompt_ids, dtype=torch.long) for t in kept],
            [torch.as_tensor(t.response_ids, dtype=torch.long) for t in kept],
            prompt_texts=[t.prompt_text for t in kept],
            response_texts=[t.response_text for t in kept],
            num_generations=n,
            pad_token_id=int(pad_id),
        )

        # from_rollout 只能把所有 response token 标成 1（离线/单轮场景没有
        # 「环境 token」这个概念）。多轮必须按归属重标：1 = 模型生成，0 = 观测。
        mask = batch[F.RESPONSE_MASK].clone()
        logprobs = torch.zeros_like(mask, dtype=torch.float32)
        max_prompt = max(len(t.prompt_ids) for t in kept)
        device = mask.device
        for i, traj in enumerate(kept):
            length = len(traj.response_ids)
            if length == 0:
                continue
            start = max_prompt
            mask[i, start:start + length] = torch.as_tensor(
                traj.response_mask, dtype=mask.dtype, device=device
            )
            logprobs[i, start:start + length] = torch.as_tensor(
                traj.logprobs, dtype=logprobs.dtype, device=device
            )

        batch[F.RESPONSE_MASK] = mask
        batch[F.ROLLOUT_LOGPROBS] = logprobs

        # 注意：不要在这里写 F.SOLUTIONS。标准答案由 prompt 侧（数据集）带进来，
        # rollout 只负责生成 —— 覆盖成 None 会让可验证奖励静默变成全零。
        batch["tool_turns"] = [float(t.turns) for t in kept]
        batch["tool_calls"] = [float(t.tool_calls) for t in kept]
        batch["tool_truncated"] = [float(t.truncated) for t in kept]
        batch.meta["tool/dropped_groups"] = len(dropped_groups)
        return batch

    # ==================================================================
    # 指标
    # ==================================================================
    def _record_metrics(
        self,
        trajectories: list[Trajectory],
        batch: Batch,
        wall: float,
        *,
        n: int,
    ) -> None:
        total = len(trajectories)
        if total == 0:
            return
        usable = [t for t in trajectories if t.usable]
        calls = sum(t.tool_calls for t in usable)
        metrics = {
            "tool/turns_mean": sum(t.turns for t in usable) / max(len(usable), 1),
            "tool/calls_per_traj": calls / max(len(usable), 1),
            # 「模型压根没写围栏」的比例：这是 agentic 训练最主要的早期失败模式，
            # 单独一个指标才能和「写了但执行报错」区分开。
            "tool/no_code_rate": (
                sum(1 for t in usable if t.tool_calls == 0) / max(len(usable), 1)
            ),
            "tool/infra_rate": 1.0 - len(usable) / total,
            "tool/truncated_rate": (
                sum(1 for t in usable if t.truncated) / max(len(usable), 1)
            ),
            "tool/prefix_mismatch": float(sum(1 for t in trajectories if t.prefix_mismatch)),
            "tool/exec_s_mean": (
                sum(t.tool_seconds for t in usable) / calls if calls else 0.0
            ),
            "rollout/tool_agent_s": wall,
            "rollout/kept_rows": float(len(batch)),
        }
        self._last = metrics
        for key, value in metrics.items():
            batch.add_metric(key, value)

    def metrics(self) -> dict[str, float]:
        return dict(self._last)

    # ==================================================================
    # 事件循环：一个引擎一个常驻 loop
    # ==================================================================
    def _submit(self, coro: Any) -> Any:
        """把协程提交到引擎自己的 loop 并等结果。

        为什么不是 ``asyncio.run``：工具会缓存 aiohttp 的 ``ClientSession``，
        而 session 绑定在创建它的 loop 上。每次 ``generate`` 起一个新 loop
        会让第二个训练步拿到「已关闭的 session」。常驻一个后台 loop 线程，
        既解决了这个问题，也让「在有 loop 的 notebook 里调用」能正常工作。
        """
        loop = self._ensure_loop()
        return asyncio.run_coroutine_threadsafe(coro, loop).result()

    def _ensure_loop(self) -> asyncio.AbstractEventLoop:
        if self._loop is not None and not self._loop.is_closed():
            return self._loop
        ready = threading.Event()

        def runner() -> None:
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            self._loop = loop
            ready.set()
            try:
                loop.run_forever()
            finally:
                loop.close()

        self._loop_thread = threading.Thread(
            target=runner, name="tool-agent-rollout", daemon=True
        )
        self._loop_thread.start()
        ready.wait()
        assert self._loop is not None
        return self._loop

    def close(self) -> None:
        """关工具 + 停后台 loop（测试里要显式调，否则会攒线程）。"""
        # 先关工具：它们可能持有绑定在这个 loop 上的 aiohttp session，
        # loop 停了就再也关不掉了。
        for tool in self._tools.values():
            closer = getattr(tool, "close", None)
            if not callable(closer):
                continue
            try:
                if asyncio.iscoroutinefunction(closer):
                    if self._loop is not None and not self._loop.is_closed():
                        self._submit(closer())
                else:
                    closer()
            except Exception as exc:  # pragma: no cover
                logger.warning("关闭工具 %s 失败：%r", tool.name, exc)

        loop = self._loop
        if loop is not None and not loop.is_closed():
            loop.call_soon_threadsafe(loop.stop)
        if self._loop_thread is not None:
            self._loop_thread.join(timeout=5.0)
        self._loop = None
        self._loop_thread = None


# =====================================================================
# 系统提示
# =====================================================================
def render_tool_system_prompt(tools: Sequence[BaseTool]) -> str:
    """把工具说明写进 system prompt。

    这段文本是**训练数据的一部分**（模型见到的上下文），不是注释：改它等价于
    换任务。所以工具名、参数名、终止约定都在这里显式写死，而不是靠模型猜。
    """
    names = ", ".join(sorted({tool.name for tool in tools})) or "(none)"
    return (
        "You are a reasoning assistant that can run code.\n"
        "\n"
        f"Available tools: {names}.\n"
        "To use a tool, write a single fenced code block:\n"
        "\n"
        "```python\n"
        "# your code here\n"
        "```\n"
        "\n"
        "The code runs in an isolated sandbox and its stdout/stderr is appended "
        "as an observation. Use print() to inspect values. You can call the tool "
        "multiple times.\n"
        "When you already know the final answer, reply with the answer and do "
        "NOT write a code block — that ends the episode."
    )
