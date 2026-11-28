"""vLLM 生成后端：colocate / server 两种模式 + 权重同步。

从 TRL ``trl/generation`` 摘取并适配本项目：
- 多模态（image features）全部移除，generate 只吃 token id 列表；
- ``VLLMGeneration`` 面向训练循环（accelerate 分布式），``VLLMClient`` 面向
  独立 vLLM 服务器的 HTTP + NCCL 权重同步，``AsyncVLLMClient`` 是 scale-out
  路径的轻量客户端。
"""
from generation.async_vllm_client import AsyncVLLMClient
from generation.distributed import DistributedBackend
from generation.generation_utils import empty_cache
from generation.import_utils import is_vllm_available
from generation.vllm_client import VLLMClient

__all__ = [
    "AsyncVLLMClient",
    "DistributedBackend",
    "VLLMClient",
    "VLLMGeneration",
    "empty_cache",
    "is_vllm_available",
]

if is_vllm_available():
    from generation.vllm_generation import VLLMGeneration

    __all__.append("VLLMGeneration")
