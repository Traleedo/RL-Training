"""Distributed training backend abstraction.

参考 TRL ``trl/distributed.py``。把 DeepSpeed ZeRO / FSDP 的后端差异藏在
统一的上下文管理器后面：在不需要相应操作的后端上，这些上下文管理器是
no-op，调用方不用写 if/else。
"""
from contextlib import contextmanager

__all__ = ["DistributedBackend"]


class DistributedBackend:
    """Abstracts distributed backend specifics (DeepSpeed ZeRO, FSDP) behind a uniform API.

    Detects the active backend once at construction from ``accelerator.state``, then provides
    context managers that are no-ops on backends where the operation is not needed.
    """

    def __init__(self, accelerator):
        ds_plugin = accelerator.state.deepspeed_plugin
        fsdp_plugin = getattr(accelerator.state, "fsdp_plugin", None)
        self.zero_stage = ds_plugin.zero_stage if ds_plugin else 0
        self.fsdp_version = getattr(fsdp_plugin, "fsdp_version", None) if fsdp_plugin else None

    @property
    def is_zero3(self) -> bool:
        """Whether DeepSpeed ZeRO Stage 3 is active."""
        return self.zero_stage == 3

    @property
    def is_fsdp(self) -> bool:
        """Whether FSDP (any version) is active."""
        return self.fsdp_version is not None

    @contextmanager
    def gather_params(self, params):
        """Gather sharded parameters under DeepSpeed ZeRO-3; no-op otherwise.

        Args:
            params (iterable of `torch.nn.Parameter`): Parameters to gather.
        """
        if self.is_zero3:
            import deepspeed

            with deepspeed.zero.GatheredParameters(params):
                yield
        else:
            yield

    @contextmanager
    def summon_full_params(self, module, **kwargs):
        """Materialize full FSDP v1 parameters; no-op for FSDP v2 or non-FSDP backends.

        FSDP v2 parameters are always accessible and require no explicit materialization.

        Args:
            module (`torch.nn.Module`): The FSDP-wrapped module.
            **kwargs: Forwarded to ``FSDP.summon_full_params`` (e.g. ``recurse``, ``writeback``).
        """
        if self.fsdp_version == 1:
            from torch.distributed.fsdp import FullyShardedDataParallel as FSDP

            with FSDP.summon_full_params(module, **kwargs):
                yield
        else:
            yield
