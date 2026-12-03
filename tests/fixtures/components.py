"""测试用的假组件集合。

这些东西还承担第二个角色：**「新增一个组件」的参考模板**。
README 里的 SOP 指的是这里 —— 照抄一个文件改改就能用。

它们全都注册在 ``fixture_*`` 名字下，与真实组件不会冲突。
注意这里用的是**真模型 + 真自动微分**（见 ``tiny_lm.py``），
不是返回常量的 stub，否则验证不了梯度。
"""

from __future__ import annotations

from typing import Any

import torch

from core import interfaces as F
from core.base_advantage import AdvantageEstimator
from core.base_loss import LossTerm
from core.base_model import Actor
from core.base_processor import RewardProcessor
from core.base_rollout import RolloutEngine
from core.base_scorer import Scorer
from core.batch import Batch
from core.registry import register
from core.tensor_ops import broadcast_sequence_to_tokens, gather_token_logprobs, masked_mean

from tests.fixtures.tiny_lm import TinyCausalLM, encode_prompt
from tests.fixtures.tok import FakeTokenizer

__all__ = [
    "TinyPolicyActor",
    "TinyRolloutEngine",
    "ResponseMeanScorer",
    "GroupNormalizeProcessor",
    "GlobalNormalizeProcessor",
    "DropAllProcessor",
    "BroadcastAdvantage",
    "SimpleGAE",
    "PolicyGradientLoss",
    "KLPenaltyLoss",
    "ValueLoss",
]


# =====================================================================
# 模型与 rollout
# =====================================================================
@register("actor", "fixture_tiny")
class TinyPolicyActor(Actor):
    """把 ``TinyCausalLM`` 包成 Actor。

    模型参数从配置的原始类型（int/float）构造，所以 YAML 里不需要塞 Python 对象。
    """

    def __init__(
        self,
        model: Any = None,
        model_config: Any = None,
        tokenizer: Any = None,
        vocab_size: int = 64,
        d_model: int = 32,
        nhead: int = 2,
        n_layers: int = 1,
        max_positions: int = 256,
    ) -> None:
        super().__init__()
        self.model_config = model_config
        if tokenizer is None:
            # 与 HF 实现一致：actor 自己**拥有**分词器（hf_actor 从
            # model_config.name_or_path 建一个），别的组件从它那里借。
            # 离线家族的数据集就是这么拿到分词器的（bind_tokenizer）。
            tokenizer = FakeTokenizer(vocab_size=vocab_size)
        self.tokenizer = tokenizer
        if model is None:
            model = TinyCausalLM(
                vocab_size=vocab_size,
                d_model=d_model,
                nhead=nhead,
                n_layers=n_layers,
                max_positions=max_positions,
            )
        self._model = model

    @property
    def module(self):
        return self._model

    def logprobs(self, batch: Batch) -> Batch:
        batch.require(F.INPUT_IDS, F.ATTENTION_MASK, who="TinyPolicyActor")
        outputs = self._model(
            input_ids=batch[F.INPUT_IDS], attention_mask=batch[F.ATTENTION_MASK]
        )
        batch[F.CURR_LOGPROBS] = gather_token_logprobs(outputs.logits, batch[F.INPUT_IDS])
        return batch

    def parameters(self):
        return (p for p in self._model.parameters() if p.requires_grad)

    def named_parameters(self):
        return ((n, p) for n, p in self._model.named_parameters() if p.requires_grad)

    def train(self, mode: bool = True) -> None:
        self._model.train(mode)


@register("rollout", "fixture_tiny")
class TinyRolloutEngine(RolloutEngine):
    """逐 token 采样生成，然后重新前向算 logprob。

    行序严格遵守契约：等价于 ``repeat_interleave(prompts, num_generations)``。
    """

    def __init__(
        self,
        model: Any,
        tokenizer: Any = None,
        vocab_size: int = 64,
        prompt_length: int = 3,
        num_generations: int = 1,
        max_new_tokens: int = 6,
        temperature: float = 1.0,
        top_p: float = 1.0,
    ) -> None:
        super().__init__(
            num_generations=num_generations,
            max_new_tokens=max_new_tokens,
            temperature=temperature,
            top_p=top_p,
        )
        self._model = model
        self.tokenizer = tokenizer
        self.vocab_size = int(vocab_size)
        self.prompt_length = int(prompt_length)

    def generate(
        self,
        prompts: list[str],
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
        num_generations = params["num_generations"]
        expanded = [p for p in prompts for _ in range(num_generations)]
        prompt_ids = [
            torch.tensor(
                encode_prompt(p, self.vocab_size, self.prompt_length), dtype=torch.long
            )
            for p in expanded
        ]

        steps = params["max_new_tokens"]
        temp = params["temperature"]

        response_ids: list[torch.Tensor] = []
        response_texts: list[str] = []
        with torch.no_grad():
            for prompt in prompt_ids:
                sequence = prompt.tolist()
                generated: list[int] = []
                for _ in range(steps):
                    ids = torch.tensor([sequence], dtype=torch.long)
                    logits = self._model(input_ids=ids).logits[0, -1]
                    probs = torch.softmax(logits / max(temp, 1e-6), dim=-1)
                    token = int(torch.multinomial(probs, num_samples=1))
                    generated.append(token)
                    sequence.append(token)
                response_ids.append(torch.tensor(generated, dtype=torch.long))
                response_texts.append(" ".join(str(t) for t in generated))

        # from_rollout 是唯一决定 response_mask 对齐的地方 —— fixture 也走它，
        # 于是 fixture 与真实实现共用同一条对齐路径。
        batch = Batch.from_rollout(
            prompt_ids,
            response_ids,
            prompt_texts=expanded,
            response_texts=response_texts,
            num_generations=num_generations,
            pad_token_id=0,
        )

        # 重新前向算行为策略的 logprob（决策：不用生成过程中的 scores）
        with torch.no_grad():
            outputs = self._model(
                input_ids=batch[F.INPUT_IDS], attention_mask=batch[F.ATTENTION_MASK]
            )
            batch[F.ROLLOUT_LOGPROBS] = gather_token_logprobs(
                outputs.logits, batch[F.INPUT_IDS]
            ).detach()
        return batch


# =====================================================================
# 打分与奖励处理
# =====================================================================
@register("scorer", "fixture_response_mean")
class ResponseMeanScorer(Scorer):
    """确定性的规则打分：response token id 的均值。

    选择这个函数是因为它满足两个要求：完全确定（不引入随机性，测试可复现），
    且组间有差异（否则归一化之后优势全为 0，梯度测试会假阴性）。
    """

    def __init__(self, scale: float = 1.0) -> None:
        super().__init__()
        self.scale = float(scale)

    def score(self, batch: Batch) -> Batch:
        batch.require(F.INPUT_IDS, F.RESPONSE_MASK, who="ResponseMeanScorer")
        ids = batch[F.INPUT_IDS].float()
        mask = batch[F.RESPONSE_MASK].float()
        batch[F.REWARDS] = self.scale * (ids * mask).sum(-1) / mask.sum(-1).clamp(min=1.0)
        return batch


@register("processor", "fixture_group_normalize")
class GroupNormalizeProcessor(RewardProcessor):
    """GRPO 的组内 ``(r - μ) / σ``。

    这条是 ``normalizes_rewards = True`` 的样板 —— 忘了声明它，
    「归一化做两次」的冲突检查就会失效。
    """

    normalizes_rewards = True

    def __init__(self, eps: float = 1e-6) -> None:
        super().__init__()
        self.eps = float(eps)

    def process(self, batch: Batch) -> Batch:
        rewards = batch[F.REWARDS]
        group_size = int(batch.meta.get(F.NUM_GENERATIONS, 1))
        if group_size < 2:
            raise ValueError(
                "组内归一化需要 num_generations >= 2；只有一条采样时标准差恒为 0，"
                "归一化会把奖励全部压成 0。单采样场景请用全局归一化。"
            )
        groups = rewards.reshape(-1, group_size)
        mean = groups.mean(dim=1, keepdim=True)
        std = groups.std(dim=1, keepdim=True, unbiased=False)
        batch[F.REWARDS] = ((groups - mean) / (std + self.eps)).reshape(-1)
        return batch


@register("processor", "fixture_drop_all")
class DropAllProcessor(RewardProcessor):
    """把整个批次丢空 —— 故障注入，用来验证 trainer 的空批次守卫。

    它刻意不是 ``dynamic_filter``：守卫的测试不该因为 ``dynamic_filter`` 自己有 bug
    而变红。两者要能各自独立地失败。
    """

    changes_batch_size = True

    def __init__(self, keep_ratio: float = 0.0) -> None:
        super().__init__()
        self.keep_ratio = float(keep_ratio)

    def process(self, batch: Batch) -> Batch:
        n = len(batch)
        keep = int(n * self.keep_ratio)
        keep_mask = torch.zeros(n, dtype=torch.bool)
        if keep:
            keep_mask[:keep] = True
        return batch.filter(keep_mask)


@register("processor", "fixture_global_normalize")
class GlobalNormalizeProcessor(RewardProcessor):
    """整个 batch 上的 ``(r - μ) / σ``。单采样（num_generations=1）场景用这个。"""

    normalizes_rewards = True

    def __init__(self, eps: float = 1e-6) -> None:
        super().__init__()
        self.eps = float(eps)

    def process(self, batch: Batch) -> Batch:
        rewards = batch[F.REWARDS]
        if rewards.numel() < 2:
            raise ValueError("全局归一化需要至少 2 个样本")
        batch[F.REWARDS] = (rewards - rewards.mean()) / (rewards.std(unbiased=False) + self.eps)
        return batch


# =====================================================================
# 优势
# =====================================================================
@register("advantage", "fixture_broadcast")
class BroadcastAdvantage(AdvantageEstimator):
    """把序列级奖励直接广播成逐 token 优势。无 critic 的算法（GRPO 一类）用它。"""

    def compute(self, batch: Batch) -> Batch:
        batch.require(F.REWARDS, F.RESPONSE_MASK, who="BroadcastAdvantage")
        batch[F.ADVANTAGES] = broadcast_sequence_to_tokens(
            batch[F.REWARDS], batch[F.RESPONSE_MASK]
        )
        return batch


@register("advantage", "fixture_gae")
class SimpleGAE(AdvantageEstimator):
    """简化版 GAE：奖励只落在最后一个 response token 上，其余为 0。

    需要 ``rollout_values`` —— 所以选它就会把 Critic 拉起来。
    这是用来验证「依赖声明 -> 模型构建」这条推导链的。
    """

    requires = frozenset({F.REWARDS, F.ROLLOUT_VALUES, F.RESPONSE_MASK})
    provides = frozenset({F.ADVANTAGES, F.RETURNS})

    def __init__(self, gamma: float = 0.99, lam: float = 0.95) -> None:
        super().__init__()
        self.gamma = float(gamma)
        self.lam = float(lam)

    def compute(self, batch: Batch) -> Batch:
        batch.require(F.REWARDS, F.ROLLOUT_VALUES, F.RESPONSE_MASK, who="SimpleGAE")
        values = batch[F.ROLLOUT_VALUES]
        mask = batch[F.RESPONSE_MASK]
        rewards = batch[F.REWARDS]

        advantages = torch.zeros_like(values)
        returns = torch.zeros_like(values)

        for row in range(values.shape[0]):
            positions = mask[row].nonzero(as_tuple=False).flatten().tolist()
            if not positions:
                continue
            last = positions[-1]
            row_values = values[row]
            gae = 0.0
            for position in reversed(positions):
                reward = rewards[row] if position == last else torch.zeros((), dtype=values.dtype)
                next_value = row_values[position + 1] if position + 1 < values.shape[1] else 0.0
                delta = reward + self.gamma * next_value - row_values[position]
                gae = delta + self.gamma * self.lam * gae
                advantages[row, position] = gae
                returns[row, position] = gae + row_values[position]

        batch[F.ADVANTAGES] = advantages * mask
        batch[F.RETURNS] = returns * mask
        return batch


# =====================================================================
# 损失项
# =====================================================================
@register("loss", "fixture_policy_gradient")
class PolicyGradientLoss(LossTerm):
    """``-Σ adv · logπ``，标准的 REINFORCE 项。有真梯度，是最小的有效策略损失。"""

    requires = frozenset({F.CURR_LOGPROBS, F.RESPONSE_MASK, F.ADVANTAGES})
    grad_fields = frozenset({F.CURR_LOGPROBS})

    def __init__(self, normalize_by_length: bool = False) -> None:
        super().__init__()
        self.normalize_by_length = bool(normalize_by_length)

    def name(self) -> str:
        return "fixture_policy_gradient"

    def compute(self, batch: Batch) -> tuple[torch.Tensor, dict[str, float]]:
        mask = batch[F.RESPONSE_MASK]
        logprobs = batch[F.CURR_LOGPROBS]
        advantages = batch[F.ADVANTAGES]
        loss = -masked_mean(logprobs * advantages, mask)
        metrics = {
            # 指标里的值要 detach：它们只是给人看的，不该挂在计算图上，
            # 而且 float(带梯度张量) 会触发 UserWarning。
            "mean_advantage": float(masked_mean(advantages, mask).detach()),
            "mean_logprob": float(masked_mean(logprobs, mask).detach()),
        }
        return loss, metrics


@register("loss", "fixture_kl")
class KLPenaltyLoss(LossTerm):
    """``mean(logπ - logπ_ref)``。

    演示**条件依赖**：``coef == 0`` 时把自己对 ``ref_logprobs`` 的依赖退掉，
    于是 Reference 模型根本不会被加载。这是 ``needed`` 做成实例属性的直接收益。
    """

    requires = frozenset({F.CURR_LOGPROBS, F.RESPONSE_MASK, F.REF_LOGPROBS})
    grad_fields = frozenset({F.CURR_LOGPROBS})

    def __init__(self, coef: float = 1.0) -> None:
        super().__init__()
        self.coef = float(coef)
        if self.coef == 0.0:
            # 系数为 0 时这个项恒等于 0，没必要把整个 Reference 模型拉起来
            self.release(F.REF_LOGPROBS)

    def name(self) -> str:
        return "fixture_kl"

    def compute(self, batch: Batch) -> tuple[torch.Tensor, dict[str, float]]:
        mask = batch[F.RESPONSE_MASK]
        delta = batch[F.CURR_LOGPROBS] - batch[F.REF_LOGPROBS]
        loss = self.coef * masked_mean(delta, mask)
        return loss, {"mean_kl": float(masked_mean(delta, mask).detach())}


@register("loss", "fixture_value")
class ValueLoss(LossTerm):
    """``mean((V - return)^2)``。需要可微的 ``values``。"""

    requires = frozenset({F.VALUES, F.RETURNS, F.RESPONSE_MASK})
    grad_fields = frozenset({F.VALUES})

    def __init__(self, clip_eps: float | None = None) -> None:
        super().__init__()
        self.clip_eps = clip_eps

    def name(self) -> str:
        return "fixture_value"

    def compute(self, batch: Batch) -> tuple[torch.Tensor, dict[str, float]]:
        mask = batch[F.RESPONSE_MASK]
        values = batch[F.VALUES]
        returns = batch[F.RETURNS]
        loss = masked_mean((values - returns) ** 2, mask)
        return loss, {"mean_value": float(masked_mean(values, mask).detach())}
