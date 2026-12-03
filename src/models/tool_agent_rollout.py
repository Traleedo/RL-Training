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

__all__ = [
    "FencedCodeParser",
    "ToolAgentRolloutEngine",
    "render_tool_system_prompt",
]

from models.TurnBackend import TurnBackend, HFTurnBackend, VllmTurnBackend, TurnSample

logger = logging.getLogger(__name__)


def _as_id_list(encoded: Any) -> list[int]:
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

class FencedCodeParser:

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


class _NoToolParser:
    """无工具模式的解析器：任何文本都不构成工具调用。

    引擎循环对 ``parse() is None`` 的处理是「自然结束」，所以配上它之后
    第一轮纯文本就收尾 —— 引擎其余逻辑（mask 标注、预算、批量编排）原样
    复用，不需要单独维护一个单轮引擎。
    """

    parameter = ""

    def parse(self, text: str) -> tuple[str, dict[str, Any]] | None:
        return None



@dataclass
class Trajectory:
    """一条轨迹的 token 流。三个列表等长，索引即序列位置（相对 response 起点）。"""

    prompt_text: str
    group: int
    instance_id: str
    task: Any = None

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


@register("rollout", "tool_agent")
class ToolAgentRolloutEngine(RolloutEngine):
    def __init__(
        self,
        model: Any = None,
        tokenizer: Any = None,
        *,
        tools: Sequence[Any] | None = None,
        backend: TurnBackend | str | None = None,
        vllm_config: dict[str, Any] | None = None,
        parser: FencedCodeParser | None = None,
        code_tool: str | None = "python_exec",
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
        code_languages: Sequence[str] | None = None,
        code_parameter: str | None = None,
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
            logger.warning(
                "recompute_logprobs=False 被忽略：tool_agent 固定对每轮重算 logprob。"
            )
        self.max_total_tokens = int(max_total_tokens)
        self.max_tool_seconds = float(max_tool_seconds)
        self.min_new_tokens = int(min_new_tokens)
        self.observation_role = str(observation_role)

        self._tools = self._build_tools(tools, sandbox_url=sandbox_url)
        if code_tool is None or str(code_tool) == "":
            # 无工具模式：不给 code_tool 也不给 tools，引擎退化为「最多
            # max_turns 轮、但第一轮纯文本就自然结束」的单轮生成 —— 任何
            # 不调工具的模型都能用它训练/评测，mask 语义与带工具时完全一致
            # （assistant 全程 mask=1，没有观测段）。
            if self._tools:
                raise ValueError(
                    "code_tool 未设置（无工具模式）时不应配置 tools："
                    "没有解析器就没有工具调用，配了也永远不会被执行。"
                )
            self.code_tool = None
            self.parser = parser or _NoToolParser()
            self._fence_lang = ""
        else:
            self.code_tool = str(code_tool)
            if self.code_tool not in self._tools:
                raise ValueError(
                    f"code_tool={self.code_tool!r} 不在已构建的工具里 "
                    f"{sorted(self._tools)}。检查 rollout.tools 配置。"
                )
            _langs = (
                tuple(code_languages)
                if code_languages is not None
                else ("sql", "sqlite", "")
                if self.code_tool == "sql_exec"
                else ("python", "py", "")
            )
            _param = (
                code_parameter
                if code_parameter is not None
                else "sql"
                if self.code_tool == "sql_exec"
                else "code"
            )
            self.parser = parser or FencedCodeParser(
                tool_name=self.code_tool,
                languages=_langs,
                parameter=_param,
            )
            self._fence_lang = next((lang for lang in _langs if lang), "")

        if isinstance(backend, str):
            backend = self._build_backend(
                backend,
                model=model,
                tokenizer=tokenizer,
                vllm_config=vllm_config,
            )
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
        elif not self._tools:
            # 无工具模式：默认不注入任何工具说明（模型直接回答问题）。
            # 想要自己的 system prompt 就显式传字符串。
            text = ""
        else:
            text = render_tool_system_prompt(
                self._tools.values(),
                fence_lang=self._fence_lang,
                parameter=self.parser.parameter,
            )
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

    @staticmethod
    def _build_backend(
        backend: str,
        *,
        model: Any,
        tokenizer: Any,
        vllm_config: dict[str, Any] | None,
    ) -> Any:

        if backend == "hf":
            if model is None or tokenizer is None:
                raise ValueError(
                    "backend='hf' 需要 model + tokenizer（trainer 会传入）。"
                )
            return None  # 落回默认 HFTurnBackend 分支
        if backend == "vllm":
            from generation.import_utils import is_vllm_available

            if not is_vllm_available():
                raise ImportError(
                    "backend='vllm' 需要 vllm（以及 accelerate），当前环境没有安装。\n"
                    "  pip install vllm accelerate   # 需要 Linux + CUDA\n"
                    "或把 rollout.backend 改回 'hf'。"
                )
            if model is None or tokenizer is None:
                raise ValueError(
                    "backend='vllm' 需要 model + tokenizer（trainer 会传入）。"
                )
            from accelerate import Accelerator
            from generation.vllm_generation import VLLMGeneration

            cfg = dict(vllm_config or {})
            # logprobs=0 是硬契约（见 VllmTurnBackend.__init__ 的说明）：
            # vLLM 对每个生成位置返回采样 token 自己的原始策略 logprob，
            # 多轮没有事后重算的机会，所以这里写死、配置不可覆盖。
            cfg.setdefault("logprobs", 0)
            if cfg.get("logprobs") != 0:
                raise ValueError(
                    "vllm_config.logprobs 必须是 0（返回采样 token 自己的 logprob）,"
                    f"收到 {cfg.get('logprobs')!r}。"
                )
            vllm_gen = VLLMGeneration(
                model=model,
                accelerator=Accelerator(),
                processing_class=tokenizer,
                **cfg,
            )
            return VllmTurnBackend(vllm_gen, tokenizer)
        raise ValueError(f"未知的 backend {backend!r}；支持 'hf' / 'vllm'")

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
                task=rec if isinstance(rec, dict) else None,
            )
            for g, (rec, text) in enumerate(zip(prompts, texts))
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
        tool = self._tools.get(self.code_tool)  # 无工具模式为 None
        active: list[Trajectory] = []
        for job in jobs:
            job._messages = [
                *self._system_messages,
                {"role": "user", "content": job.prompt_text},
            ]
            try:
                if tool is not None:
                    await tool.create(job.instance_id, task=job.task)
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
        tool = self._tools.get(self.code_tool)  # 无工具模式为 None
        traj._messages = [
            *self._system_messages,
            {"role": "user", "content": traj.prompt_text},
        ]

        try:
            if tool is not None:
                await tool.create(traj.instance_id, task=traj.task)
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
            if tool is not None:
                try:
                    await tool.release(traj.instance_id)
                except Exception as exc:  # pragma: no cover
                    logger.warning(
                        "工具 release 失败（轨迹 %s）：%r", traj.instance_id, exc
                    )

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

        # 注意：不要在这里写 F.SOLUTIONS 之外的「新答案」。标准答案由 prompt
        # 侧（数据集）带进来，rollout 只做搬运 —— 覆盖成 None 会让可验证奖励
        # 静默变成全零。
        tasks = [t.task for t in kept]
        if any(isinstance(t, dict) and t.get("solutions") is not None for t in tasks):
            if not all(
                isinstance(t, dict) and t.get("solutions") is not None
                for t in tasks
            ):
                raise ValueError(
                    "prompt 记录必须统一携带 solutions（全部带或全部不带），"
                    f"收到 {sum(1 for t in tasks if isinstance(t, dict) and t.get('solutions') is not None)}"
                    f"/{len(tasks)} 条带答案"
                )
            batch[F.SOLUTIONS] = [str(t["solutions"]) for t in tasks]
            # 记录级引用字段（sql_execution_reward 等 scorer 按需消费）：
            # 记录里带了就逐行透传，行序与 batch 完全一致。
            for key in ("seed_file", "db_id"):
                if all(
                    isinstance(t, dict) and t.get(key) is not None
                    for t in tasks
                ):
                    batch[key] = [str(t[key]) for t in tasks]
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

    def sync_weights(self, actor_module: Any = None) -> None:
        """把训练侧权重推到生成后端（trainer 每步 duck-type 调用）。

        HF 后端没有这个概念（生成与训练共享同一个模型对象），静默跳过；
        vLLM 后端（colocate 的推理副本 / server 的独立进程）**必须**同步，
        否则 rollout 采的是旧策略，ratio 会系统性偏离 1。
        """
        sync = getattr(self._backend, "sync_weights", None)
        if callable(sync):
            sync(actor_module)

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



def render_tool_system_prompt(
    tools: Sequence[BaseTool],
    *,
    fence_lang: str = "python",
    parameter: str = "code",
) -> str:

    names = ", ".join(sorted({tool.name for tool in tools})) or "(none)"
    lines = [
        "You are a reasoning assistant that can run code.",
        "",
        f"Available tools: {names}.",
    ]
    # 工具自带的使用约定（如 sql_exec 的「每次调用从原始库开始」）也是契约
    # 的一部分——只列名字会让模型靠猜，猜错就是 reward 掉坑。
    for tool in sorted(tools, key=lambda t: t.name):
        description = " ".join(str(tool.description).split())
        if description:
            lines.append(f"- {tool.name}: {description}")
    lines += [
        "",
        "To use a tool, write a single fenced code block:",
        "",
        f"```{fence_lang}",
        f"# your {parameter} here",
        "```",
        "",
        "The code runs in an isolated sandbox and its stdout/stderr is appended "
        "as an observation. You can call the tool multiple times.",
        "When you already know the final answer, reply with the answer and do "
        "NOT write a code block — that ends the episode.",
    ]
    return "\n".join(lines)
