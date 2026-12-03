"""测试用的参考模型与价值模型夹具（纯 torch，不依赖 transformers）。"""

from __future__ import annotations

import copy
from typing import Any

import torch
from torch import nn

from core import interfaces as F
from core.base_model import Critic, Reference
from core.batch import Batch
from core.registry import register
from core.tensor_ops import gather_token_logprobs

from tests.fixtures.tiny_lm import TinyCausalLM

__all__ = ["TinyFrozenReference", "TinyValueCritic", "TinySharedValueCritic"]


@register("reference", "fixture_tiny_frozen")
class TinyFrozenReference(Reference):
    """独立加载一份自己的权重并冻结。

    与真实实现一样**不共享 actor 权重** —— 共享会导致参考策略随 actor 漂移，
    KL 惩罚变成自己减自己。fixture 忠实模拟这一点，否则就验证不到正确的接线。
    """

    def __init__(
        self,
        model_config: Any = None,
        tokenizer: Any = None,
        vocab_size: int = 64,
        d_model: int = 32,
        nhead: int = 2,
        n_layers: int = 1,
        max_positions: int = 256,
        seed: int = 1234,
    ) -> None:
        super().__init__()
        # 用一个固定种子初始化，与 actor 的随机初始化不同 ——
        # 于是 ref_logprobs 与 curr_logprobs 在训练初期就不相等，
        # KL 项的测试才有意义。
        generator_state = torch.get_rng_state()
        torch.manual_seed(seed)
        model = TinyCausalLM(
            vocab_size=vocab_size,
            d_model=d_model,
            nhead=nhead,
            n_layers=n_layers,
            max_positions=max_positions,
        )
        torch.set_rng_state(generator_state)

        for param in model.parameters():
            param.requires_grad_(False)
        model.eval()
        self._model = model
        self.tokenizer = tokenizer

    @property
    def module(self):
        return self._model

    def logprobs(self, batch: Batch) -> Batch:
        batch.require(F.INPUT_IDS, F.ATTENTION_MASK, who="TinyFrozenReference")
        with torch.no_grad():
            outputs = self._model(
                input_ids=batch[F.INPUT_IDS], attention_mask=batch[F.ATTENTION_MASK]
            )
            logprobs = gather_token_logprobs(outputs.logits, batch[F.INPUT_IDS])
        batch[F.REF_LOGPROBS] = logprobs.detach()
        return batch

    def parameters(self):
        return iter(())

    def train(self, mode: bool = True) -> None:
        self._model.eval()          # 永远 eval

    def state_dict(self) -> dict[str, Any]:
        return {}                    # 冻结副本不进 checkpoint


@register("critic", "fixture_tiny_value")
class TinyValueCritic(Critic):
    """用一个线性投影把微型 LM 的 logits 变成逐 token 价值。

    这不是一个有意义的「价值函数」设计，但它**真的是可微的** ——
    而这里的测试要验证的就是梯度能否穿过 critic 传回去，而不是 value head 该长什么样。

    ``backbone=`` 是 ``hf_shared_value`` 的镜像：传了就从它**复制**一份
    （而不是自造一个），不传就保持原来的行为。于是「共享骨架」这条路径能在
    本机跑通与真实组件相同的接线 —— deepcopy、接 head、梯度只走 critic 自己
    的参数 —— 而不只是被读到源码里。
    """

    def __init__(
        self,
        model_config: Any = None,
        tokenizer: Any = None,
        vocab_size: int = 64,
        d_model: int = 32,
        nhead: int = 2,
        n_layers: int = 1,
        max_positions: int = 256,
        backbone: Any = None,
        freeze_backbone: bool = False,
    ) -> None:
        super().__init__()
        if backbone is None:
            self._model = TinyCausalLM(
                vocab_size=vocab_size,
                d_model=d_model,
                nhead=nhead,
                n_layers=n_layers,
                max_positions=max_positions,
            )
        else:
            # 复制，不是别名。别名会让 value loss 的梯度改到策略的权重上，
            # 而且不报任何错 —— 这正是真实实现必须 deepcopy 的理由。
            self._model = copy.deepcopy(backbone)
        self.value_head = nn.Linear(self._model.vocab_size, 1)
        if freeze_backbone:
            for param in self._model.parameters():
                param.requires_grad_(False)
        self.tokenizer = tokenizer

    @property
    def module(self):
        # 与真实实现一致：暴露出骨架本身。checkpoint 的键由下面的
        # state_dict / load_state_dict 加前缀，不走基类的默认实现。
        return self._model

    def to(self, device):
        # 镜像 hf_shared_value：module 只返回骨架，value_head 是平级的另一个
        # 模块，必须一起搬。
        self._model.to(device)
        self.value_head.to(device)
        return self

    def forward_values(self, batch: Batch, *, detach: bool = False) -> Batch:
        batch.require(F.INPUT_IDS, F.ATTENTION_MASK, who="TinyValueCritic")
        target = F.ROLLOUT_VALUES if detach else F.VALUES
        context = torch.no_grad() if detach else torch.enable_grad()
        with context:
            outputs = self._model(
                input_ids=batch[F.INPUT_IDS], attention_mask=batch[F.ATTENTION_MASK]
            )
            values = self.value_head(outputs.logits).squeeze(-1)
        batch[target] = values.detach() if detach else values
        return batch

    def parameters(self):
        params = list(self._model.parameters()) + list(self.value_head.parameters())
        return (p for p in params if p.requires_grad)

    def named_parameters(self):
        merged = list(self._model.named_parameters()) + [
            (f"value_head.{n}", p) for n, p in self.value_head.named_parameters()
        ]
        return ((n, p) for n, p in merged if p.requires_grad)

    def train(self, mode: bool = True) -> None:
        self._model.train(mode)

    def state_dict(self) -> dict[str, Any]:
        state = {f"backbone.{k}": v.detach().cpu() for k, v in self._model.state_dict().items()}
        state.update({f"value_head.{k}": v.detach().cpu() for k, v in self.value_head.state_dict().items()})
        return state

    def load_state_dict(self, state: dict[str, Any]) -> None:
        backbone = {k[len("backbone."):]: v for k, v in state.items() if k.startswith("backbone.")}
        head = {k[len("value_head."):]: v for k, v in state.items() if k.startswith("value_head.")}
        self._model.load_state_dict(backbone)
        self.value_head.load_state_dict(head)


@register("critic", "fixture_tiny_shared_value")
class TinySharedValueCritic(TinyValueCritic):
    """``fixture_tiny_value`` 的共享骨架版 —— 与 ``hf_shared_value`` 同一条路径。

    ``needs_actor_backbone`` 是**唯一**的声明方式：``RLTrainer`` 据此把 actor
    的 module 注入进来。没有它，这个类就只能自己造一个底座。
    """

    needs_actor_backbone = True

    def __init__(self, *args: Any, backbone: Any = None, **kwargs: Any) -> None:
        if backbone is None:
            # 刻意硬失败：如果注入没有发生，这个 fixture 会安静地自造一个底座
            # 并让测试全部通过 —— 那正是最该被抓住的情况（测试全绿，机制已死）。
            raise ValueError(
                "fixture_tiny_shared_value 构建时没有拿到 backbone=。"
                "这说明 RLTrainer 的 needs_actor_backbone 注入没有发生 —— "
                "或者这个 fixture 被从装配路径之外的地方构建了。"
            )
        super().__init__(*args, backbone=backbone, **kwargs)
