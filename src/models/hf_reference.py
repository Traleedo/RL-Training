from __future__ import annotations

import logging
from typing import Any, Iterator

import torch
from torch import nn

from core import interfaces as F
from core.base_model import Reference
from core.batch import Batch
from core.registry import register
from core.tensor_ops import gather_token_logprobs

from models.hf_common import load_causal_lm

__all__ = ["HFFrozenReference"]

logger = logging.getLogger(__name__)


@register("reference", "hf_frozen")
class HFFrozenReference(Reference):
    """独立加载一份权重并冻结。"""

    def __init__(
        self,
        model_config: Any,
        tokenizer: Any = None,
        model: nn.Module | None = None,
    ) -> None:
        super().__init__()
        self.model_config = model_config
        if model is None:
            model, tokenizer = load_causal_lm(model_config, tokenizer)
        self._model = model
        self.tokenizer = tokenizer

        for param in self._model.parameters():
            param.requires_grad_(False)
        self._model.eval()

    # ------------------------------------------------------------------
    @property
    def module(self) -> nn.Module:
        return self._model

    def logprobs(self, batch: Batch) -> Batch:
        """前向，写 **detached** 的 ``ref_logprobs``。

        设备适配在这里做而不是指望调用方：trainer 的调用顺序是
        「reference 先算（此时 batch 还在 CPU）→ 再 freeze + 上卡」，
        因为 ``ref_logprobs`` 在 ``FROZEN_BEFORE_TRAIN`` 里，freeze 之后
        就写不进去了。所以输入先搬到模型设备，结果写回 batch 原设备 ——
        后续 ``batch.to(device)`` 会把它一起带走，两次搬运都发生在
        no_grad 里，没有额外开销。
        """
        batch.require(F.INPUT_IDS, F.ATTENTION_MASK, who="HFFrozenReference")
        model_device = next(self._model.parameters()).device
        input_ids = batch[F.INPUT_IDS].to(model_device)
        attention_mask = batch[F.ATTENTION_MASK].to(model_device)
        with torch.no_grad():
            outputs = self._model(
                input_ids=input_ids,
                attention_mask=attention_mask,
            )
            logprobs = gather_token_logprobs(outputs.logits, input_ids)
        batch[F.REF_LOGPROBS] = logprobs.detach().to(batch[F.INPUT_IDS].device)
        return batch

    # ------------------------------------------------------------------
    def parameters(self) -> Iterator[nn.Parameter]:
        return iter(())          # 冻结模型没有可训练参数

    def train(self, mode: bool = True) -> None:
        self._model.eval()       # 永远保持 eval（dropout 关闭）

    def state_dict(self) -> dict[str, Any]:
        """参考模型的权重**不进 checkpoint**。

        它是由基座模型加载出来的冻结副本，可以从配置重新构造，
        存一份纯属浪费磁盘与时间。
        """
        return {}
