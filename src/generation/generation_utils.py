"""缓存清理工具（从 TRL generation_utils 摘出）。

``sync_weights`` 已收编为 ``VLLMGeneration`` 的方法（见 vllm_generation.py）。
"""
import torch

from transformers.utils import (
    is_torch_mlu_available,
    is_torch_mps_available,
    is_torch_npu_available,
    is_torch_xpu_available,
)

__all__ = ["empty_cache"]


def empty_cache() -> None:
    """Empties the cache of the available torch device.

    Checks for the availability of different torch devices (CUDA, MLU, MPS, NPU, XPU) and empties
    the cache of the first available device it finds. Defaults to the CUDA cache.
    """
    if is_torch_mlu_available():
        torch.mlu.empty_cache()
    elif is_torch_mps_available():
        torch.mps.empty_cache()
    elif is_torch_npu_available():
        torch.npu.empty_cache()
    elif is_torch_xpu_available():
        torch.xpu.empty_cache()
    else:
        torch.cuda.empty_cache()
