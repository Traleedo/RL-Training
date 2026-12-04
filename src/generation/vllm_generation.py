"""vLLM-based generation backend for RL trainers.

参考 TRL ``trl/generation/vllm_generation.py`` 补全。与原版的差异：

- **多模态全部移除**：generate 只接受 token id 列表，image features /
  ProcessorMixin logit_bias / multi_modal_data 相关分支一律不留；
- TRL 的 ``ProfilingContext`` 不引入，``profiler`` 参数接受任意
  context manager，默认 no-op；
- ``sync_weights``（原在 TRL trainer 里，本项目摘出的散函数）收编为类方法，
  配套的 ``_iter_named_params`` / ``_merge_lora`` / FSDP 遍历一并在本文件。
"""
import logging
import math
import os
import socket
from contextlib import nullcontext
from typing import TYPE_CHECKING, Iterator

import torch
import transformers
from accelerate.utils import broadcast_object_list, gather_object, is_peft_model
from packaging.version import Version
from torch import nn
from torch.distributed.fsdp import FullyShardedDataParallel as FSDP
from transformers import PreTrainedModel, PreTrainedTokenizerBase, is_bitsandbytes_available
from transformers.utils import (
    is_peft_available,
    is_torch_mlu_available,
    is_torch_mps_available,
    is_torch_npu_available,
    is_torch_xpu_available,
)

from generation.distributed import DistributedBackend
from generation.import_utils import is_vllm_available
from generation.vllm_client import VLLMClient

if TYPE_CHECKING:
    from accelerate import Accelerator
    from peft import PeftModel

if is_peft_available():
    from peft import LoraConfig
    from peft.utils import ModulesToSaveWrapper
    try:
        from peft.tuners.lora import LoraLayer, ParamWrapper
    except ImportError:
        # 旧版 peft 没有 ParamWrapper（新版才把 base 参数包装进 ParamWrapper）。
        # 该分支只影响 PEFT 模型的权重同步（LoRA delta out-of-place 合并）；
        # 全参模型不受影响，ParamWrapper=None 时退回 get_base_layer() 路径。
        from peft.tuners.lora import LoraLayer

        ParamWrapper = None

if is_bitsandbytes_available():
    import bitsandbytes as bnb

if is_vllm_available():
    from vllm import LLM, RequestOutput, SamplingParams
    from vllm.sampling_params import StructuredOutputsParams

logger = logging.getLogger(__name__)


def empty_cache() -> None:
    """Empties the cache of the available torch device (CUDA / MLU / MPS / NPU / XPU)."""
    if is_torch_mlu_available():
        torch.mlu.empty_cache()
    elif transformers.utils.is_torch_mps_available():
        torch.mps.empty_cache()
    elif transformers.utils.is_torch_npu_available():
        torch.npu.empty_cache()
    elif transformers.utils.is_torch_xpu_available():
        torch.xpu.empty_cache()
    else:
        torch.cuda.empty_cache()


def extract_logprobs(all_outputs: list["RequestOutput"]):
    """Extract logprobs and token IDs from vLLM generation outputs.

    Returns logprobs and token IDs sorted by rank (most probable first). Each returned list has
    shape (num_sequences, seq_len, num_logprobs), where num_logprobs is determined by the
    ``logprobs`` parameter passed to vLLM (1 when ``logprobs=0``, up to N+1 when ``logprobs=N``).
    NaN logprob values are replaced with ``None``.
    """
    all_logprobs = []
    all_token_ids = []
    for outputs in all_outputs:
        for output in outputs.outputs:
            if output.logprobs is None:
                return None, None
            seq_logprobs = []
            seq_token_ids = []
            for lp in output.logprobs:
                sorted_items = sorted(lp.items(), key=lambda x: x[1].rank)
                seq_token_ids.append([token_id for token_id, _ in sorted_items])
                seq_logprobs.append([None if math.isnan(item.logprob) else item.logprob for _, item in sorted_items])
            all_logprobs.append(seq_logprobs)
            all_token_ids.append(seq_token_ids)
    return all_logprobs, all_token_ids


@torch.no_grad()
def _merge_lora(module: "LoraLayer", weight: torch.Tensor) -> torch.Tensor:
    """Merge the active adapters of a LoRA layer into the weight it adapts, out of place.

    The training model is left untouched: merging into it and unmerging after the sync leaves
    rounding errors in the frozen weight (TRL #7423), and the unmerge can land before vLLM has
    read the merged weight (TRL #8003).
    """
    merged = weight
    for adapter in module.active_adapters:
        if adapter in module.lora_variant:  # e.g. DoRA
            merged = module.lora_variant[adapter].merge_safe(module, adapter, merged)
        elif adapter in module.lora_A or adapter in module.lora_embedding_A:
            merged = merged + module.get_delta_weight(adapter)
    return merged.to(weight.dtype)


class VLLMGeneration:
    """Handles vLLM-based generation for trainers: init (colocate/server), generate, weight sync."""

    def __init__(
        self,
        model: "PreTrainedModel | PeftModel",
        accelerator: "Accelerator",
        processing_class: PreTrainedTokenizerBase,
        # vLLM configuration
        mode: str = "colocate",
        structured_outputs_regex: str | None = None,
        # Server mode configuration
        server_base_url: str | None = None,
        server_host: str = "0.0.0.0",
        server_port: int = 8000,
        server_timeout: float = 240.0,
        group_port: int = 51216,
        # Colocate mode configuration
        tensor_parallel_size: int = 1,
        gpu_memory_utilization: float = 0.9,
        max_model_length: int | None = None,
        max_num_seqs: int | None = None,
        enable_sleep_mode: bool = False,
        model_impl: str = "auto",
        trust_remote_code: bool = False,
        # Generation configuration
        repetition_penalty: float = 1.0,
        temperature: float = 1.0,
        top_p: float = 1.0,
        top_k: int = 0,
        min_p: float = 0.0,
        max_completion_length: int = 16,
        logprobs: int | None = 0,
        generation_kwargs: dict | None = None,
        return_sampling_mask: bool = False,
    ):
        self.model = model
        self.accelerator = accelerator
        self._dist = DistributedBackend(accelerator)
        self.processing_class = processing_class

        # vLLM configuration
        self.mode = mode
        self.structured_outputs_regex = structured_outputs_regex

        # Server mode configuration
        self.server_base_url = server_base_url
        self.server_host = server_host
        self.server_port = server_port
        self.group_port = group_port
        self.server_timeout = server_timeout

        # Colocate mode configuration
        self.tensor_parallel_size = tensor_parallel_size
        self.gpu_memory_utilization = gpu_memory_utilization
        self.max_model_length = max_model_length
        self.max_num_seqs = max_num_seqs
        self.enable_sleep_mode = enable_sleep_mode
        self.model_impl = model_impl
        self.trust_remote_code = trust_remote_code

        # Generation configuration
        self.repetition_penalty = repetition_penalty
        self.temperature = temperature
        self.top_p = top_p
        self.top_k = top_k
        self.min_p = min_p
        self.max_completion_length = max_completion_length
        self.logprobs = logprobs
        self.generation_kwargs = dict(generation_kwargs or {})
        self.return_sampling_mask = return_sampling_mask

        # Tensor names, dtypes and shapes streamed to the server on each weight sync. Collected on
        # the first sync, as it requires gathering the parameters, and constant afterwards.
        self._weight_metadata = None

        if is_peft_model(model):
            # The weight sync sends vLLM the base weights with the LoRA deltas merged in, which
            # other PEFT methods and LoRA biases don't fit
            if any(not isinstance(config, LoraConfig) or config.lora_bias for config in model.peft_config.values()):
                raise ValueError(
                    "vLLM generation with a PEFT model supports LoRA adapters without `lora_bias` only: the weight "
                    "sync sends vLLM the base weights with the LoRA deltas merged in."
                )
            # vLLM holds tied word embeddings as one tensor, so PEFT must not train separate copies of them: #7955
            base_model = model.get_base_model()
            embeddings = [base_model.get_input_embeddings(), base_model.get_output_embeddings()]
            originals = [m.original_module if isinstance(m, ModulesToSaveWrapper) else m for m in embeddings]
            if originals[0].weight is originals[1].weight and embeddings[0].weight is not embeddings[1].weight:
                names = {module: name.rsplit(".", 1)[-1] for name, module in base_model.named_modules()}
                copies = " and ".join(f"`{names[m]}`" for m in embeddings if isinstance(m, ModulesToSaveWrapper))
                raise ValueError(
                    "The model ties its input embeddings and output layer, but PEFT's `modules_to_save` trains them "
                    "as separate copies, which vLLM cannot hold. Set `ensure_weight_tying=True` in the PEFT config "
                    f"(PEFT >= 0.18) to train a single copy, or remove {copies} from `modules_to_save`."
                )

        self._init_vllm()

    def _init_vllm(self):
        model = self.model
        accelerator = self.accelerator

        if not is_vllm_available():
            raise ImportError(
                "vLLM is not available. Please install it with `pip install vllm` to use VLLMGeneration."
            )

        if self.mode == "server":
            if accelerator.is_main_process:
                if self.server_base_url is not None:
                    base_url = self.server_base_url
                else:
                    base_url = f"http://{self.server_host}:{self.server_port}"
                self.vllm_client = VLLMClient(
                    base_url=base_url, group_port=self.group_port, connection_timeout=self.server_timeout
                )
                self.vllm_client.init_communicator(device=accelerator.device)

        elif self.mode == "colocate":
            # Make sure tensor_parallel_size group size evenly divides the world size - each group
            # should have the same number of ranks
            if not accelerator.num_processes % self.tensor_parallel_size == 0:
                raise ValueError(
                    f"tensor_parallel_size ({self.tensor_parallel_size}) must divide world size "
                    f"({accelerator.num_processes}) evenly."
                )

            if self.tensor_parallel_size > 1:
                # Create subgroups of ranks for TP, each group with `tensor_parallel_size` ranks.
                # For example, if world_size=8 and tensor_parallel_size=2 -> groups: [0,1], [2,3], [4,5], [6,7]
                self.tp_group, _ = torch.distributed.new_subgroups_by_enumeration(
                    [
                        list(range(i * self.tensor_parallel_size, (i + 1) * self.tensor_parallel_size))
                        for i in range(accelerator.num_processes // self.tensor_parallel_size)
                    ]
                )

            # vLLM requires the environment variables to be set for distributed training.
            os.environ["RANK"] = str(accelerator.process_index)
            os.environ["LOCAL_RANK"] = str(accelerator.local_process_index)
            os.environ["WORLD_SIZE"] = str(accelerator.num_processes)
            # Ensure distributed rendezvous variables are set without colliding across concurrent runs
            ensure_master_addr_port()

            if is_bitsandbytes_available():
                for _, module in model.named_modules():
                    if isinstance(module, bnb.nn.Linear8bitLt):
                        raise ValueError("vLLM does not support in-flight 8-bit quantization.")

            # Build LLM initialization kwargs
            self.llm = LLM(
                model=model.name_or_path,
                tensor_parallel_size=self.tensor_parallel_size,
                gpu_memory_utilization=self.gpu_memory_utilization,
                max_model_len=self.max_model_length,
                max_num_seqs=self.max_num_seqs,
                enable_sleep_mode=self.enable_sleep_mode,
                model_impl=self.model_impl,
                distributed_executor_backend="external_launcher",
                # Feed identical seed for tp groups to ensure sampling results are the same across workers
                seed=accelerator.process_index // self.tensor_parallel_size,
                # Latest vLLM v1 memory profiler is misled by the high default value (32768) -
                # thinking there's not enough memory. vLLM < 0.35 crashes at warmup if this
                # exceeds max_num_seqs * max_model_len (TRL #8601).
                max_num_batched_tokens=min(4096, (self.max_num_seqs or 256) * self.max_model_length)
                if self.max_model_length is not None
                else 4096,
                # Important so temperature scaling/logit tweaking affects the TIS log probs
                logprobs_mode="processed_logprobs",
                trust_remote_code=self.trust_remote_code,
                # Not passed otherwise: vLLM < 0.28 doesn't accept it
                **({"return_sampling_mask": True} if self.return_sampling_mask else {}),
                # The extensible KV cache (vLLM >= 0.34) caps torch's allocator for the whole process
                # and keeps the cap while asleep, so the colocated trainer could not use the memory
                # that sleep frees.
                **({"enable_extensible_kv_cache": False} if is_vllm_available(min_version="0.34.0") else {}),
            )
            if self.enable_sleep_mode:
                self.llm.sleep(level=2)
            # Sleep level 2 discards the weights; track it so that generate() knows it must re-push them
            self._llm_weights_sleeping = self.enable_sleep_mode
        else:
            raise ValueError(f"vllm_mode must be either 'server' or 'colocate', got '{self.mode}'.")

        # When using vLLM, the main process is responsible for loading the model weights. This can
        # cause process desynchronization and seems to lead to DeepSpeed hanging during
        # initialization. To prevent this, synchronize all processes after vLLM has been fully
        # initialized.
        accelerator.wait_for_everyone()

    # ------------------------------------------------------------------
    # Weight sync
    # ------------------------------------------------------------------
    def sync_weights(self):
        """Synchronize model weights to vLLM.

        Handles FSDP, DeepSpeed, PEFT weight synchronization.
        """
        # Wake up vLLM weights before loading to ensure device memory is mapped. Without this,
        # load_weights() writes to freed/unmapped memory when sleep mode is active. TRL #5142
        if self.mode == "colocate" and self.enable_sleep_mode:
            empty_cache()  # required to avoid OOM in some cases
            self.llm.wake_up(tags=["weights"])
            self._llm_weights_sleeping = False

        accelerator = self.accelerator

        if self.mode == "server":
            # The server must know every tensor it is about to receive before the first one is
            # broadcast, so the parameters are walked once to collect their metadata, and streamed
            # on subsequent passes.
            if self._weight_metadata is None:
                self._weight_metadata = [
                    (name, str(param.dtype).removeprefix("torch."), list(param.shape))
                    for name, param in self._iter_named_params()
                ]
            if accelerator.is_main_process:
                self.vllm_client.update_named_params(self._weight_metadata, self._iter_named_params())
            else:
                for _ in self._iter_named_params():  # take part in the gather collectives
                    pass
        elif self.mode == "colocate":
            for name, param in self._iter_named_params():
                self.llm.llm_engine.model_executor.driver_worker.model_runner.model.load_weights([(name, param)])

        # Reset cache on vLLM
        if self.mode == "server" and accelerator.is_main_process:
            self.vllm_client.reset_prefix_cache()
        elif self.mode == "colocate":
            self.llm.reset_prefix_cache()

    def _iter_named_params(self) -> Iterator[tuple[str, torch.Tensor]]:
        """Iterate over the model parameters, materialized one at a time under the name vLLM expects.

        Handles FSDP, DeepSpeed and PEFT. Gathering a parameter is a collective operation, so every
        process must iterate, even the ones that don't push the weights anywhere.
        """
        model = self.model
        if is_peft_model(model):
            # The weight each LoRA layer adapts, which vLLM receives with the adapters merged in
            lora_layers = {
                module.get_param() if ParamWrapper is not None and isinstance(module, ParamWrapper) else module.get_base_layer().weight: module
                for module in model.modules()
                if isinstance(module, LoraLayer)
            }
            # With DeepSpeed ZeRO Stage 3, the full model is gathered at once, so that the adapters
            # of each LoRA layer are gathered along with the weight they adapt.
            with self._dist.gather_params(list(model.parameters())):
                # Read the vLLM weights while parameters are gathered
                if self._dist.is_fsdp:
                    # note if using FSDP, gather_params is a no-op
                    # For PEFT with FSDP we need to use the memory efficient post-order traversal
                    yield from self._iter_fsdp_params(model, lora_layers)
                else:
                    # DeepSpeed ZeRO-3 with PEFT
                    for name, param in model.named_parameters():
                        # When using PEFT, we need to recover the original parameter name
                        name = name.removeprefix("base_model.model.").replace(".base_layer", "")
                        # Skip PEFT layers: they don't exist in vLLM, and they are merged into the
                        # weights they adapt.
                        if model.prefix in name:
                            continue
                        # When module to save, remove its prefix and discard the original module
                        # and the other adapters' copies (e.g. a "ref" adapter)
                        if "original_module" in name or (
                            "modules_to_save." in name and "modules_to_save.default." not in name
                        ):
                            continue
                        name = self._fix_param_name_to_vllm(name, extra_prefixes=["modules_to_save.default."])
                        weight = param.data
                        # vLLM holds the model unquantized, so bitsandbytes 4-bit weights are sent
                        # dequantized
                        if is_bitsandbytes_available() and isinstance(param, bnb.nn.Params4bit):
                            weight = bnb.functional.dequantize_4bit(param.data, param.quant_state)
                        if param in lora_layers:
                            weight = _merge_lora(lora_layers[param], weight)
                        yield name, weight
                # Parameters will automatically be repartitioned when exiting the context
        else:
            # For non-PEFT models, simply gather (if needed) and read each parameter individually.
            if self._dist.is_fsdp:
                yield from self._iter_fsdp_params(model, {})
            else:
                for name, param in model.named_parameters():
                    name = self._fix_param_name_to_vllm(name)
                    with self._dist.gather_params([param]):
                        yield name, param.data

    def _fix_param_name_to_vllm(self, name: str, extra_prefixes: list[str] | None = None) -> str:
        """Fix parameter name for vLLM compatibility."""
        extra_prefixes = extra_prefixes or []
        prefixes = ["_checkpoint_wrapped_module."] + extra_prefixes
        for prefix in prefixes:
            name = name.replace(prefix, "")
        return name

    def _iter_fsdp_params(self, model: nn.Module, lora_layers: dict):
        """Dispatch FSDP parameter iteration to the version-appropriate method."""
        if self._dist.fsdp_version == 1:
            yield from self._iter_fsdp1_params(model)
        elif self._dist.fsdp_version == 2:
            yield from self._iter_fsdp2_params(model, lora_layers)

    def _iter_fsdp1_params(self, module: nn.Module, prefix: str = "", visited: set[str] | None = None):
        """Memory-efficient post-order traversal of FSDP modules to extract full parameters."""
        # For FSDP1, we need to recurse into children and also use summon_full_params
        if visited is None:
            visited = set()
        for child_name, child_module in module.named_children():
            child_prefix = f"{prefix}.{child_name}" if prefix else child_name
            yield from self._iter_fsdp1_params(child_module, prefix=child_prefix, visited=visited)
        if isinstance(module, FSDP):
            with FSDP.summon_full_params(module, recurse=False, writeback=False):
                for param_name, param in module.named_parameters():
                    full_name = f"{prefix}.{param_name}" if prefix else param_name
                    full_name = self._fix_param_name_to_vllm(full_name, extra_prefixes=["_fsdp_wrapped_module."])
                    if full_name in visited:
                        continue  # skip FSDP subtrees already traversed
                    visited.add(full_name)
                    yield full_name, param.data

    def _iter_fsdp2_params(self, module: nn.Module, lora_layers: dict):
        """FSDP2-specific parameter iteration."""
        # For FSDP2, module.named_parameters() covers all parameters and yields tied weights once,
        # as vLLM requires
        for name, param in module.named_parameters():
            # When using PEFT, we need to recover the original parameter name
            name = name.removeprefix("base_model.model.").replace(".base_layer", "")
            # Skip PEFT layers: they don't exist in vLLM, and they are merged into the weights they
            # adapt.
            if is_peft_model(module) and module.prefix in name:
                continue
            # When module to save, remove its prefix and discard the original module and the other
            # adapters' copies (e.g. a "ref" adapter)
            if "original_module" in name or ("modules_to_save." in name and "modules_to_save.default." not in name):
                continue
            name = self._fix_param_name_to_vllm(name, extra_prefixes=["modules_to_save.default."])
            if param in lora_layers:
                param = _merge_lora(lora_layers[param], param)
            if param.is_cpu:
                param = param.to(self.accelerator.device)
            param = param.full_tensor()
            yield name, param

    # ------------------------------------------------------------------
    # Generation
    # ------------------------------------------------------------------
    def generate(
        self,
        prompts: list[list[int]],
        num_generations: int,
        profiler=None,
        *,
        temperature: float | None = None,
        top_p: float | None = None,
        max_tokens: int | None = None,
    ) -> tuple:
        """Generate completions for token-id prompts.

        Returns ``(prompt_ids, completion_ids, logprobs, logprob_token_ids, sampling_mask)``,
        aligned per-completion; ``prompt_ids`` carries ``num_generations`` duplicates of each
        unique prompt.

        ``temperature`` / ``top_p`` / ``max_tokens`` 是**本次调用**的覆盖值（None = 沿用
        构造期配置）。多轮 turn 后端每轮的生成预算不同、且希望把采样参数与 rollout
        配置对齐，所以留了这条缝；单轮引擎不传即保持原行为。
        """
        profiler = profiler or nullcontext()
        accelerator = self.accelerator

        # Sleep level 2 discards the weights, so waking up isn't enough: they must be re-pushed
        # from the training model. vLLM's `reload_weights` can't be used here, as it reloads the
        # initial checkpoint from disk rather than the current training weights.
        # See https://github.com/vllm-project/vllm/issues/29341
        if self.mode == "colocate" and self.enable_sleep_mode and self._llm_weights_sleeping:
            self.sync_weights()

        # Generate completions using vLLM: gather all prompts and use them in a single call in the
        # main process
        if self.mode == "server":
            all_prompts = gather_object(prompts)

            if accelerator.is_main_process:
                # Since 'prompts' contains 'num_generations' duplicates, we first take unique
                # prompts, and generate num_generations outputs for each one. This is faster than
                # generating outputs for each duplicate prompt individually.
                ordered_set_of_prompt_ids = all_prompts[::num_generations]

                sampling_params = {
                    "n": num_generations,
                    "repetition_penalty": self.repetition_penalty,
                    "temperature": self.temperature if temperature is None else temperature,
                    "top_p": self.top_p if top_p is None else top_p,
                    "top_k": self.top_k,
                    "min_p": 0.0 if self.min_p is None else self.min_p,
                    "max_tokens": self.max_completion_length if max_tokens is None else max_tokens,
                    "logprobs": self.logprobs,
                    "structured_outputs_regex": self.structured_outputs_regex,
                    "generation_kwargs": self.generation_kwargs,
                    "return_sampling_mask": self.return_sampling_mask,
                }
                with profiler:
                    output = self.vllm_client.generate(ordered_set_of_prompt_ids, **sampling_params)
                    payload = (
                        output["prompt_ids"],
                        output["completion_ids"],
                        output["logprobs"],
                        output.get("logprob_token_ids"),
                        output.get("sampling_mask"),
                    )
            else:
                payload = None

            # Broadcast the completions from the main process to all processes, ensuring each
            # process receives its corresponding slice.
            obj_list = [payload]
            broadcast_object_list(obj_list, from_process=0)
            all_prompt_ids, all_completion_ids, all_logprobs, all_logprob_token_ids, all_sampling_mask = obj_list[0]

            # vllm_client.generate(n=num_generations) returns num_generations completions per
            # prompt. Duplicate prompt_ids to align with per-completion entries.
            all_prompt_ids = [ids for ids in all_prompt_ids for _ in range(num_generations)]

            process_slice = slice(
                accelerator.process_index * len(prompts),
                (accelerator.process_index + 1) * len(prompts),
            )
            prompt_ids = all_prompt_ids[process_slice]
            completion_ids = all_completion_ids[process_slice]
            logprobs = all_logprobs[process_slice] if all_logprobs is not None else None
            logprob_token_ids = all_logprob_token_ids[process_slice] if all_logprob_token_ids is not None else None
            sampling_mask = all_sampling_mask[process_slice] if all_sampling_mask is not None else None

        # Generate completions using colocated vLLM instances: each device holds a vLLM copy and
        # works on their own batch of prompts
        elif self.mode == "colocate":
            generation_kwargs = {
                "n": 1,  # vLLM on each GPU generates only 1 in colocate mode
                "repetition_penalty": self.repetition_penalty,
                "temperature": self.temperature if temperature is None else temperature,
                "top_p": self.top_p if top_p is None else top_p,
                "top_k": self.top_k,
                "min_p": 0.0 if self.min_p is None else self.min_p,
                "max_tokens": self.max_completion_length if max_tokens is None else max_tokens,
                "logprobs": self.logprobs,
            }
            generation_kwargs.update(self.generation_kwargs)

            if self.structured_outputs_regex is not None:
                if generation_kwargs.get("structured_outputs") is not None:
                    logger.warning(
                        "Both `structured_outputs_regex` and `generation_kwargs['structured_outputs']` are set; "
                        "`structured_outputs_regex` takes precedence."
                    )
                generation_kwargs["structured_outputs"] = StructuredOutputsParams(regex=self.structured_outputs_regex)
            elif isinstance(structured_outputs_kwargs := generation_kwargs.get("structured_outputs"), dict):
                generation_kwargs["structured_outputs"] = StructuredOutputsParams(**structured_outputs_kwargs)
            sampling_params = SamplingParams(**generation_kwargs)

            if self.tensor_parallel_size > 1:
                # Gather prompts from all ranks in the TP group and flatten.
                # Each rank starts with its own prompts; after gathering, all ranks see the full
                # group set.
                orig_size = len(prompts)
                gathered_prompts = [None for _ in range(self.tensor_parallel_size)]
                torch.distributed.all_gather_object(gathered_prompts, prompts, group=self.tp_group)
                all_prompts = [p for sublist in gathered_prompts for p in sublist]
            else:
                all_prompts = prompts

            if self.enable_sleep_mode:
                self.llm.wake_up(tags=["kv_cache"])

            vllm_prompts = [{"prompt_token_ids": ids} for ids in all_prompts]

            # When PEFT is used, DDP gradient all-reduce only covers the small LoRA parameters, so
            # NCCL operations complete very quickly. On non-NVLink hardware, vLLM's TP NCCL
            # collective can race with NCCL's internal P2P/SHM channel cleanup from that
            # all-reduce, causing llm.generate() to hang. A barrier on the default process group
            # forces NCCL to fully drain before vLLM's TP communication starts.
            # See https://github.com/huggingface/trl/issues/3671
            if is_peft_model(self.model) and self.tensor_parallel_size > 1:
                torch.distributed.barrier(device_ids=[accelerator.local_process_index])

            with profiler:
                all_outputs = self.llm.generate(vllm_prompts, sampling_params=sampling_params, use_tqdm=False)

            all_prompt_ids = [output.prompt_token_ids for output in all_outputs]
            all_completion_ids = [output.token_ids for outputs in all_outputs for output in outputs.outputs]
            all_logprobs, all_logprob_token_ids = extract_logprobs(all_outputs)
            all_sampling_mask = None
            if self.return_sampling_mask:
                all_sampling_mask = [
                    output.sampling_mask.token_ids for outputs in all_outputs for output in outputs.outputs
                ]

            if self.tensor_parallel_size > 1:
                # Slice completions for this rank within its TP group.
                # Each rank generates all outputs — we keep only our share.
                local_rank_in_group = torch.distributed.get_rank(group=self.tp_group)
                tp_slice = slice(local_rank_in_group * orig_size, (local_rank_in_group + 1) * orig_size)
                prompt_ids = all_prompt_ids[tp_slice]
                completion_ids = all_completion_ids[tp_slice]
                logprobs = all_logprobs[tp_slice] if all_logprobs is not None else None
                logprob_token_ids = all_logprob_token_ids[tp_slice] if all_logprob_token_ids is not None else None
                sampling_mask = all_sampling_mask[tp_slice] if all_sampling_mask is not None else None
            else:
                prompt_ids = all_prompt_ids
                completion_ids = all_completion_ids
                logprobs = all_logprobs
                logprob_token_ids = all_logprob_token_ids
                sampling_mask = all_sampling_mask

            if self.enable_sleep_mode:
                self.llm.sleep(level=2)
                self._llm_weights_sleeping = True

        return prompt_ids, completion_ids, logprobs, logprob_token_ids, sampling_mask


def ensure_master_addr_port(addr: str | None = None, port: int | None = None) -> None:
    os.environ["MASTER_ADDR"] = os.environ.get("MASTER_ADDR") or addr or "localhost"

    env_port = os.environ.get("MASTER_PORT", "").strip().lower()
    if port is None and env_port not in {"", "0", "auto"}:
        try:
            port = int(env_port)
        except ValueError:
            pass

    os.environ["MASTER_PORT"] = str(_find_free_port() if port in (None, 0) else port)


def _find_free_port() -> int:
    candidates = (29500, 23456, 12355, 12345)

    def _is_port_free(port: int, host: str = "127.0.0.1") -> bool:
        try:
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
                s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
                s.bind((host, port))
                return True
        except OSError:
            return False

    for p in candidates:
        if _is_port_free(p):
            return p
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("", 0))
        return s.getsockname()[1]
