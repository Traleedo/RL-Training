"""GAE 的数值正确性。

为什么要有这个文件
------------------
``tests/test_grad_flow.py`` 只管损失项，优势估计器不在它的范围内；而 GAE 恰好是
PPO 里最容易「看起来对、其实错一个量级」的一块。它没有梯度可查（这个相位在
``no_grad`` 下跑），错了不会报错，只会让优势整体偏移，训练照样能跑。

所以这里做的是**和朴素实现逐元素对拍** —— 朴素版按行、按位置老老实实写循环，
读起来就是 GAE 的定义；被测版是向量化的实现。两者在随机 mask 上必须一致。

本文件抓到的第一个真 bug
------------------------
``next_values`` 的 mask 忘了跟着右移。原实现是::

    next_values[:, :-1] = values[:, 1:]
    next_values = next_values * mask          # ← 错：这是位置 t 的 mask

位置 ``t`` 拿到的是 ``mask[t]``，而它管的是位置 ``t`` 自己。最后一个 response
token 处 ``mask[t] = 1``，于是紧邻的 padding 列里未被清理的价值直接漏进 TD 残差。
在一个 7 长度的玩具例子上，优势从 ``4.0`` 变成 ``12.91``。

**这个 bug 只在 response 变长、response 区域内存在 padding 列时出现。**
等长数据（例如 rollout 固定生成 N 个 token）的测试永远看不到它 ——
所以下面的随机 mask 是刻意允许「前后都有 padding」的。
"""

from __future__ import annotations

import torch

from core import interfaces as F
from core.batch import Batch
from components.advantages.gae import GAEAdvantage

GAMMA = 0.9
LAM = 0.8


def naive_gae(
    values: torch.Tensor,
    rewards: torch.Tensor,
    mask: torch.Tensor,
    gamma: float = GAMMA,
    lam: float = LAM,
) -> tuple[torch.Tensor, torch.Tensor]:
    """按定义逐行逐位置实现的 GAE —— 被测实现的参照物。

    约定与实现一致：序列级奖励只落在最后一个 response token 上，
    序列末尾（含 padding）视作终止，``V`` 取 0。
    """
    batch_size, length = values.shape
    advantages = torch.zeros_like(values)
    returns = torch.zeros_like(values)

    for row in range(batch_size):
        positions = [t for t in range(length) if mask[row, t] > 0]
        if not positions:
            continue
        last = positions[-1]
        gae = 0.0
        for t in reversed(positions):
            reward = rewards[row] if t == last else torch.zeros((), dtype=values.dtype)
            has_next = t + 1 < length and mask[row, t + 1] > 0
            next_value = values[row, t + 1] if has_next else torch.zeros((), dtype=values.dtype)
            delta = reward + gamma * next_value - values[row, t]
            gae = delta + gamma * lam * gae
            advantages[row, t] = gae
            returns[row, t] = gae + values[row, t]

    return advantages * mask, returns * mask


def make_batch(
    mask: torch.Tensor, values: torch.Tensor, rewards: torch.Tensor
) -> Batch:
    return Batch(
        tensors={
            F.ROLLOUT_VALUES: values,
            F.REWARDS: rewards,
            F.RESPONSE_MASK: mask,
        }
    )


# =====================================================================
# 与朴素实现对拍
# =====================================================================
def test_matches_naive_implementation_on_random_variable_length_masks():
    """核心测试：随机变长 mask（前后都可能有 padding）上逐元素一致。"""
    torch.manual_seed(0)
    batch_size, length = 5, 9

    for trial in range(200):
        mask = torch.zeros(batch_size, length)
        for row in range(batch_size):
            span = int(torch.randint(1, length + 1, (1,)).item())
            start = int(torch.randint(0, length - span + 1, (1,)).item())
            mask[row, start : start + span] = 1.0

        values = torch.randn(batch_size, length)
        rewards = torch.randn(batch_size)

        out = GAEAdvantage(gamma=GAMMA, lam=LAM).compute(make_batch(mask, values, rewards))
        expected_a, expected_r = naive_gae(values, rewards, mask)

        assert torch.allclose(out[F.ADVANTAGES], expected_a, atol=1e-6), (
            f"第 {trial} 组 mask 上 advantages 与朴素实现不一致"
        )
        assert torch.allclose(out[F.RETURNS], expected_r, atol=1e-6), (
            f"第 {trial} 组 mask 上 returns 与朴素实现不一致"
        )


def test_matches_naive_implementation_when_all_sequences_are_full():
    """等长（无 padding）这一路也要对 —— 别为了修变长把等长弄坏。"""
    torch.manual_seed(1)
    batch_size, length = 4, 6
    mask = torch.ones(batch_size, length)
    values = torch.randn(batch_size, length)
    rewards = torch.randn(batch_size)

    out = GAEAdvantage(gamma=GAMMA, lam=LAM).compute(make_batch(mask, values, rewards))
    expected_a, expected_r = naive_gae(values, rewards, mask)

    assert torch.allclose(out[F.ADVANTAGES], expected_a, atol=1e-6)
    assert torch.allclose(out[F.RETURNS], expected_r, atol=1e-6)


# =====================================================================
# 回归：那个 padding 泄漏 bug 的最小复现
# =====================================================================
def test_padding_value_does_not_leak_into_the_last_response_token():
    """紧邻最后一个 response token 的 padding 列，其价值不得进入 TD 残差。

    这是上面那个真 bug 的最小复现。padding 位置填一个荒谬的大数（9.9），
    如果它漏进来，优势会明显变大。
    """
    mask = torch.tensor([[0.0, 0.0, 1.0, 1.0, 1.0, 0.0, 0.0]])
    clean = torch.tensor([[0.5, -0.3, 1.0, 2.0, -1.0, 0.0, 0.0]])
    poisoned = torch.tensor([[0.5, -0.3, 1.0, 2.0, -1.0, 9.9, 9.9]])
    rewards = torch.tensor([3.0])

    gae = GAEAdvantage(gamma=GAMMA, lam=LAM)
    a_clean = gae.compute(make_batch(mask, clean, rewards))[F.ADVANTAGES]
    a_poisoned = gae.compute(make_batch(mask, poisoned, rewards))[F.ADVANTAGES]

    assert torch.equal(a_clean, a_poisoned), (
        f"padding 位置的价值影响了优势：\n"
        f"  干净的值 -> {a_clean[0].tolist()}\n"
        f"  投毒的值 -> {a_poisoned[0].tolist()}\n"
        f"这说明 next_values 的 mask 没有跟着一起右移。"
    )

    # 再对一次朴素实现，确认不是「两边都错」
    expected_a, expected_r = naive_gae(clean, rewards, mask)
    assert torch.allclose(a_clean, expected_a, atol=1e-6)
    assert torch.allclose(
        gae.compute(make_batch(mask, clean, rewards))[F.RETURNS], expected_r, atol=1e-6
    )


def test_padding_positions_are_exactly_zero():
    """padding 位置上写出去的必须是 0，不能是「碰巧很小」的数。"""
    torch.manual_seed(2)
    length = 7
    mask = torch.zeros(3, length)
    mask[0, 1:4] = 1.0
    mask[1, 0:2] = 1.0
    mask[2, 4:7] = 1.0
    values = torch.randn(3, length) * 10.0
    rewards = torch.randn(3)

    out = GAEAdvantage(gamma=GAMMA, lam=LAM).compute(make_batch(mask, values, rewards))
    for field in (F.ADVANTAGES, F.RETURNS):
        tensor = out[field]
        assert torch.equal(tensor[mask == 0], torch.zeros_like(tensor[mask == 0])), (
            f"{field} 在 padding 位置上不是 0"
        )


def test_reward_lands_only_on_the_last_response_token():
    """奖励只落在最后一个 response token 上，中间的位置不拿奖励。

    用一个「只有奖励、价值全为 0」的构造把这件事单独隔离出来：
    gamma=1、lam=0 时，每个位置的优势恰好等于它的即时奖励减 0。
    """
    mask = torch.tensor([[0.0, 1.0, 1.0, 1.0, 0.0, 0.0]])
    values = torch.zeros(1, 6)
    rewards = torch.tensor([5.0])

    out = GAEAdvantage(gamma=1.0, lam=0.0).compute(make_batch(mask, values, rewards))
    advantages = out[F.ADVANTAGES][0]

    assert advantages[3].item() == 5.0, "最后一个 response token 应当拿到全部奖励"
    assert advantages[1].item() == 0.0 and advantages[2].item() == 0.0, (
        "中间的 response token 不该拿到奖励"
    )


# =====================================================================
# 依赖声明：PPO 的身份
# =====================================================================
def test_gae_declares_rollout_values_which_is_what_drags_in_the_critic():
    """``requires`` 里的 ``ROLLOUT_VALUES`` 是 PPO 与 GRPO 的唯一分界线。

    它一旦出现在某个组件的 needed 并集里，``plan_assembly`` 就会把 Critic
    构建出来；去掉它，PPO 就退化成无 critic 的算法了。所以这条值得单独钉住。
    """
    from core.base_advantage import AdvantageEstimator

    assert F.ROLLOUT_VALUES in GAEAdvantage.requires
    assert F.MODEL_FOR_FIELD[F.ROLLOUT_VALUES] == F.MODEL_CRITIC

    # 归一化归 processor，所以这里必须是 False —— 置 True 会在启动时被判冲突。
    assert GAEAdvantage.assumes_normalized_rewards is False
    assert AdvantageEstimator.assumes_normalized_rewards is False

    # 用完即弃的声明要留着，否则 rollout_values 会一路占着显存到训练相位
    assert F.ROLLOUT_VALUES in GAEAdvantage.transient_requires


def test_metrics_are_finite_and_reported():
    """metrics() 是训练时唯一能看见优势量级的地方。"""
    torch.manual_seed(3)
    mask = torch.ones(4, 5)
    values = torch.randn(4, 5)
    rewards = torch.randn(4)

    gae = GAEAdvantage(gamma=GAMMA, lam=LAM)
    gae.compute(make_batch(mask, values, rewards))
    metrics = gae.metrics()

    assert "advantage/std" in metrics and "advantage/mean" in metrics
    assert all(torch.isfinite(torch.tensor(v)) for v in metrics.values())
