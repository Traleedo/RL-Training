"""vLLM 采样引擎：把「谁来采样」委托给 :class:`generation.VLLMGeneration`。

与 :class:`HFRolloutEngine` 的分工完全同构：
本类只做三件事——

1. **prompt 预处理**：``chat_prompt_ids`` 把 str/dict 记录渲染成 token ids；
2. **采样**：交给 ``VLLMGeneration.generate``（colocate = 同进程 vLLM 引擎，
   server = 独立 ``vllm serve`` + HTTP），拿到逐条 completion 与采样端
   logprobs；
3. **装配**：``assemble_batch`` 对齐出 ``[B, L]`` 的张量、mask、group_ids，
   logprob 要么用采样端返回的（``logprob_source="vllm"``，省一次全序列前向），
   要么用 actor 重算（``"recompute"``）。

权重同步直接复用 ``VLLMGeneration.sync_weights``：colocate 走
``load_weights``，server 走 NCCL 广播，PEFT 的 adapter 会先 out-of-place
merge 再推 —— 这些易错细节都在 generation 层实现并被 TRL 验证过。

依赖是**惰性**的：``import models`` 不会 import vllm/accelerate。没装的机器
（例如 Windows 本机）注册会被跳过并给出明确提示。
"""

from __future__ import annotations

import logging
import time
from typing import TYPE_CHECKING, Any

import torch

from core import interfaces as F
from core.base_rollout import RolloutEngine
from core.registry import register
from generation.import_utils import is_vllm_available
from models.rollout_common import (
    assemble_batch,
    attach_token_logprobs,
    chat_prompt_ids,
    prompt_display_text,
    recompute_batch_logprobs,
)

if TYPE_CHECKING:
    from accelerate import Accelerator
    from transformers import PreTrainedTokenizerBase

if is_vllm_available():
    from generation.vllm_generation import VLLMGeneration

logger = logging.getLogger(__name__)

#: vLLM 的两种运行形态（与 VLLMGeneration.mode 对齐）
VLLM_MODES = ("colocate", "server")


@register("rollout", "vllm")
class VllmRolloutEngine(RolloutEngine):
    """把采样委托给 vLLM，其余全部沿用框架契约。"""

    def __init__(
        self,
        model: Any = None,
        tokenizer: "PreTrainedTokenizerBase | None" = None,
        *,
        accelerator: "Accelerator | None" = None,
        # vLLM 形态
        mode: str = "colocate",
        # server 模式参数
        server_base_url: str | None = None,
        server_host: str = "0.0.0.0",
        server_port: int = 8000,
        server_timeout: float = 240.0,
        group_port: int = 51216,
        # colocate 模式参数
        tensor_parallel_size: int = 1,
        gpu_memory_utilization: float = 0.9,
        max_model_length: int | None = None,
        max_num_seqs: int | None = None,
        enable_sleep_mode: bool = False,
        model_impl: str = "auto",
        trust_remote_code: bool = True,
        # 生成参数（RolloutEngine 基类的四个之外）
        repetition_penalty: float = 1.0,
        top_k: int = 0,
        min_p: float = 0.0,
        structured_outputs_regex: str | None = None,
        generation_kwargs: dict[str, Any] | None = None,
        # logprob 来源
        logprob_source: str | None = None,
        recompute_logprobs: bool | None = None,
        # 权重同步
        weight_sync: str = "none",
        # 基类参数
        num_generations: int = 1,
        max_new_tokens: int = 512,
        temperature: float = 1.0,
        top_p: float = 1.0,
        **_: Any,
    ) -> None:
        super().__init__(
            num_generations=num_generations,
            max_new_tokens=max_new_tokens,
            temperature=temperature,
            top_p=top_p,
        )
        if not is_vllm_available():
            raise ImportError(
                "rollout type='vllm' 需要 vllm（以及 accelerate），当前环境没有安装。\n"
                "  pip install vllm accelerate   # 需要 Linux + CUDA\n"
                "本机基准可改用 rollout type='hf'。"
            )
        if tokenizer is None:
            raise ValueError("rollout type='vllm' 需要 tokenizer（trainer 会从 actor 传入）")
        self.tokenizer = tokenizer

        self.mode = str(mode).lower()
        if self.mode not in VLLM_MODES:
            raise ValueError(f"未知的 rollout.mode {mode!r}；支持 {list(VLLM_MODES)}")

        # 兼容 hf 引擎的配置键：语义等价于 logprob_source
        if recompute_logprobs is not None and logprob_source is None:
            logprob_source = "recompute" if recompute_logprobs else "vllm"
        if logprob_source is None:
            # 默认用 vLLM 返回的采样 logprob（logprobs=0 时内层维度恰为 1，
            # 就是采样 token 自己），省掉一次 0.6B 全序列前向。
            logprob_source = "vllm"
        if logprob_source not in ("vllm", "recompute"):
            raise ValueError(
                f"未知的 logprob_source {logprob_source!r}；支持 'vllm' / 'recompute'"
            )
        self.logprob_source = logprob_source
        # vLLM 拿到的 logprob 需要可用，否则退回重算
        self._want_backend_logprobs = logprob_source == "vllm"

        if weight_sync not in ("none", "tensor"):
            raise ValueError(f"未知的 weight_sync {weight_sync!r}；支持 'none' / 'tensor'")
        self.weight_sync = weight_sync

        self._actor = model
        if self.mode == "colocate" and model is None:
            raise ValueError(
                "mode='colocate' 需要 actor 模型（vLLM 引擎要从它的 "
                "name_or_path 加载一份推理副本，并在训练中同步权重）。"
            )

        if accelerator is None:
            from accelerate import Accelerator

            accelerator = Accelerator()

        # logprob_source='vllm' 时请求 logprobs=0：内层维度恰为 1，就是采样
        # token 自己的 logprob。要 top-k 诊断信息就显式配大，本类按 token id
        # 匹配出采样位，两种形状都认。
        gen_logprobs = 0 if logprob_source == "vllm" else None

        self.vllm_gen = VLLMGeneration(
            model=model,
            accelerator=accelerator,
            processing_class=tokenizer,
            mode=self.mode,
            structured_outputs_regex=structured_outputs_regex,
            server_base_url=server_base_url,
            server_host=server_host,
            server_port=server_port,
            server_timeout=server_timeout,
            group_port=group_port,
            tensor_parallel_size=tensor_parallel_size,
            gpu_memory_utilization=gpu_memory_utilization,
            max_model_length=max_model_length,
            max_num_seqs=max_num_seqs,
            enable_sleep_mode=enable_sleep_mode,
            model_impl=model_impl,
            trust_remote_code=trust_remote_code,
            repetition_penalty=repetition_penalty,
            temperature=self.temperature,
            top_p=self.top_p,
            top_k=top_k,
            min_p=min_p,
            max_completion_length=self.max_new_tokens,
            logprobs=gen_logprobs,
            generation_kwargs=generation_kwargs,
        )

        self._last: dict[str, float] = {}
        self._warned_no_logprob = False

        logger.info("rollout 引擎：%s", self.describe())

    # ------------------------------------------------------------------
    def describe(self) -> str:
        return (
            f"VllmRolloutEngine(mode={self.mode}, logprob_source={self.logprob_source}, "
            f"weight_sync={self.weight_sync}, num_generations={self.num_generations})"
        )

    # ------------------------------------------------------------------
    def generate(
        self,
        prompts: list[str | dict],
        *,
        num_generations: int | None = None,
        max_new_tokens: int | None = None,
        temperature: float | None = None,
        top_p: float | None = None,
        **gen_kwargs: Any,
    ) -> "torch.Tensor":
        params = self.resolve(
            num_generations=num_generations,
            max_new_tokens=max_new_tokens,
            temperature=temperature,
            top_p=top_p,
        )
        n = params["num_generations"]
        if not prompts:
            raise ValueError("generate 收到空的 prompt 列表")

        # VLLMGeneration 的契约：**入口是展开后的列表**（同一 prompt 连续重复
        # n 次），它内部用 all_prompts[::n] 去重采样、再展开对齐回来。这正好
        # 也是 Batch.from_rollout 依赖的组顺序契约，两边一致，无需再排。
        unique_prompt_ids = [chat_prompt_ids(self.tokenizer, p) for p in prompts]
        expanded_ids = [ids for ids in unique_prompt_ids for _ in range(n)]

        t0 = time.perf_counter()
        prompt_ids, completion_ids, logprobs, logprob_token_ids, _sampling_mask = (
            self.vllm_gen.generate(expanded_ids, num_generations=n)
        )
        self._last["rollout/backend_s"] = time.perf_counter() - t0

        prompt_tensors = [torch.as_tensor(ids, dtype=torch.long) for ids in prompt_ids]
        response_tensors = [torch.as_tensor(ids, dtype=torch.long) for ids in completion_ids]
        response_texts = [
            self.tokenizer.decode(ids, skip_special_tokens=True) for ids in completion_ids
        ]

        batch = assemble_batch(
            self.tokenizer,
            prompt_tensors,
            response_tensors,
            prompt_texts=[prompt_display_text(p) for p in prompts for _ in range(n)],
            response_texts=response_texts,
            num_generations=n,
        )

        # 标准 answer 由 prompt 侧数据带进来（GSM8K 式 {"prompt", "solutions"}），
        # 引擎只做搬运：按组展开写 F.SOLUTIONS，ruled scorer 的 requires 才能过。
        # tool_agent 的注释是同一契约：「标准答案由 prompt 侧带进来」。
        has_solution = [
            isinstance(p, dict) and p.get("solutions") is not None for p in prompts
        ]
        if any(has_solution):
            if not all(has_solution):
                raise ValueError(
                    "prompt 记录必须统一携带 solutions（全部带或全部不带），"
                    f"收到 {sum(has_solution)}/{len(prompts)} 条带答案"
                )
            batch[F.SOLUTIONS] = [
                str(p["solutions"]) for p in prompts for _ in range(n)
            ]

        if self._want_backend_logprobs and logprobs is not None:
            sampled = self._sampled_logprobs(completion_ids, logprobs, logprob_token_ids)
            if sampled is not None:
                batch = attach_token_logprobs(batch, sampled)
            else:
                batch = self._recompute(batch)
        else:
            batch = self._recompute(batch)

        tokens = int(batch["response_mask"].sum())
        elapsed = self._last["rollout/backend_s"]
        self._last["rollout/backend_tokens_per_s"] = tokens / elapsed if elapsed > 0 else 0.0
        return batch

    # ------------------------------------------------------------------
    @staticmethod
    def _sampled_logprobs(
        completion_ids: list[list[int]],
        logprobs: list[list[list[float | None]]],
        logprob_token_ids: list[list[list[int]]],
    ) -> list[list[float]] | None:
        """从 vLLM 的 top-k logprobs 里抽出**采样 token** 的那个。

        - ``logprobs=0``（本引擎的默认请求）：每个位置内层维度恰为 1，直接取；
        - top-k 请求：采样 token 一定在候选里（vLLM 契约），按 token id 匹配。
        """
        out: list[list[float]] = []
        for i, seq in enumerate(logprobs):
            if len(seq) != len(completion_ids[i]):
                return None  # 长度不对齐（EOS 截断差异），退回重算
            row: list[float] = []
            for j, candidates in enumerate(seq):
                if not candidates:
                    return None
                if len(candidates) == 1:
                    value = candidates[0]
                else:
                    ids_row = logprob_token_ids[i][j]
                    tid = completion_ids[i][j]
                    if tid not in ids_row:
                        return None
                    value = candidates[ids_row.index(tid)]
                if value is None:  # NaN 被规范化成 None —— 采样 logprob 缺失
                    return None
                row.append(float(value))
            out.append(row)
        return out

    def _recompute(self, batch):
        """actor 重算行为策略 logprob（采样端没给或给了但对不齐时）。"""
        if self._actor is None:
            raise ValueError(
                "logprob_source='recompute' 需要 actor 模型，但构造时没有传 model。"
            )
        if self._want_backend_logprobs and not self._warned_no_logprob:
            self._warned_no_logprob = True
            logger.warning(
                "vLLM 未返回可用的采样 logprob，退回 logprob_source='recompute'"
                "（多一次全序列前向）。"
            )
        return recompute_batch_logprobs(self._actor, batch)

    # ------------------------------------------------------------------
    def sync_weights(self, actor_module: Any = None) -> None:
        if self.weight_sync == "none":
            return
        if actor_module is not None and actor_module is not self._actor:
            # VLLMGeneration 持有构造时的模型引用；换了模块（例如 resume 后
            # 重新加载）就更新引用，让 _iter_named_params 读到新参数。
            self.vllm_gen.model = actor_module
        self.vllm_gen.sync_weights()

    def metrics(self) -> dict[str, float]:
        return dict(self._last)

    def close(self) -> None:
        # colocate 的 vLLM 引擎随进程退出；server 模式要关掉 NCCL 权重组，
        # 否则服务端会一直等在那个 socket 上。
        client = getattr(self.vllm_gen, "vllm_client", None)
        if client is not None:
            client.close_communicator()
