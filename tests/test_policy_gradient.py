"""通用策略梯度项：三个旋钮各自到底改变了什么。

这个文件最重要的两条：

- ``test_three_reductions_give_three_different_numbers_on_unequal_lengths``
  —— 证明 ``reduction`` 不是装饰性参数；
- ``test_clip_higher_frees_what_symmetric_clipping_would_have_pinned``
  —— 证明 DAPO 与 PPO 的差别真的只是上下界，不是另一套逻辑。

``ppo_clip`` 的全部行为由 ``test_ppo_clip_is_exactly_the_general_loss_with_ppo_defaults``
一条钉住：它与 ``policy_gradient`` 的 PPO 默认值逐位相等。这条一旦红，
说明重构改变了既有配置的训练语义。
"""

from __future__ import annotations

import math

import pytest
import torch

from core import interfaces as F
from core.batch import Batch

from components.losses.policy_gradient import REDUCTIONS, PolicyGradientLoss
from components.losses.ppo_clip import PPOClippedLoss


def make_batch(
    log_ratio,
    advantages,
    mask,
    *,
    grad: bool = False,
) -> Batch:
    """``log_ratio`` 给定 ratio = exp(curr − rollout)；rollout 固定为 0。

    这样 ratio 的值就等于 ``exp(log_ratio)``，测试里可以直接用真数思考。
    三个参数都按 ``[B, L]`` 直接传，本函数不再补维度 —— 多包一层会让形状
    变成 ``[1, 1, L]``，而全局归约仍然给出「看起来对的」标量，把形状错误
    藏到只有按行索引（也就是梯度检查）时才暴露。
    """
    log_ratio = torch.tensor(log_ratio, dtype=torch.float32)
    curr = log_ratio.clone()
    if grad:
        curr.requires_grad_(True)
    return Batch(
        tensors={
            F.CURR_LOGPROBS: curr,
            F.ROLLOUT_LOGPROBS: torch.zeros_like(log_ratio),
            F.ADVANTAGES: torch.tensor(advantages, dtype=torch.float32),
            F.RESPONSE_MASK: torch.tensor(mask, dtype=torch.float32),
        }
    )


def term(**kwargs) -> PolicyGradientLoss:
    return PolicyGradientLoss(**kwargs)


# =====================================================================
# 归约模式
# =====================================================================
def test_three_reductions_give_three_different_numbers_on_unequal_lengths():
    """长度不等时三种归约给出三个不同的数 —— 否则这个参数是摆设。

    ratio 恒为 1（不裁剪），于是 objective 就是 advantages 本身：

    - 第 0 行：3 个 response token，每 token 优势 1 -> 行和 3，行均值 1
    - 第 1 行：2 个 response token，每 token 优势 3 -> 行和 6，行均值 3

    ==================  ==========================================  =====
    模式                算法                                        值
    ==================  ==========================================  =====
    ``seq_mean``        (3/3 + 6/2) / 2                             2.0
    ``token_mean``      (3 + 6) / (3 + 2)                           1.8
    ``seq_sum``         (3 + 6) / 2                                 4.5
    ==================  ==========================================  =====

    三者给出三个数，但**差异的性质不同**，这一点常被读错：

    - ``seq_mean`` 与前两者之间是**权重分配**的差异 —— 它让短序列说话更响；
    - ``seq_sum`` 与 ``token_mean`` 之间**只是一个逐批次标量**（见下一条测试），
      也就是同一个梯度方向配了不同的学习率。

    所以「给出三个不同的数」不等于「三种模式在语义上都不同」。
    """
    batch = make_batch(
        log_ratio=[[0.0] * 4, [0.0] * 4],
        advantages=[[1.0, 1.0, 1.0, 0.0], [3.0, 3.0, 0.0, 0.0]],
        mask=[[1.0, 1.0, 1.0, 0.0], [1.0, 1.0, 0.0, 0.0]],
    )

    expected = {"seq_mean": 2.0, "token_mean": 1.8, "seq_sum": 4.5}
    actual = {
        mode: -float(term(reduction=mode).compute(batch)[0]) for mode in REDUCTIONS
    }

    assert actual == pytest.approx(expected)
    assert len(set(actual.values())) == 3, "三种模式必须给出三个不同的值"


def test_seq_sum_and_token_mean_differ_by_a_batch_scalar_not_by_weighting():
    """``seq_sum`` / ``token_mean`` 的比值只由 mask 决定，与 advantages 无关。

    那条比值就是本批的平均 response 长度 ``(1/B)·Σ_i|o_i|``。这说明两者给出
    **完全相同的梯度方向**，换用它们等价于缩放有效学习率 —— 也就是说
    Dr.GRPO 在「固定除数」上的两种写法是同一件事，不必纠结选哪个。

    验证方式是换一组 advantage 值、要求比值不变。如果实现里不小心混进了
    按长度加权的痕迹，比值就会随 advantages 变化 —— 那才是真正的语义分歧。
    """
    mask = [[1.0, 1.0, 1.0], [1.0, 1.0, 0.0]]      # |o| = 3, 2 -> 平均 2.5
    ratios = []
    for advantages in (
        [[1.0, 1.0, 1.0], [3.0, 3.0, 0.0]],
        [[2.0, -5.0, 0.5], [0.25, 7.0, 0.0]],
    ):
        batch = make_batch(
            log_ratio=[[0.0] * 3, [0.0] * 3],
            advantages=advantages,
            mask=mask,
        )
        values = {
            mode: -float(term(reduction=mode).compute(batch)[0])
            for mode in ("seq_sum", "token_mean")
        }
        ratios.append(values["seq_sum"] / values["token_mean"])

    assert ratios[0] == pytest.approx(2.5, rel=1e-6)
    assert ratios[1] == pytest.approx(ratios[0], rel=1e-6)


def test_identical_lengths_make_seq_mean_and_token_mean_agree():
    """长度全等时两种归约退化成同一个数 —— 这说明上面的差异确实来自长度。

    反向验证：如果减少归约的实现写错了（例如 seq_mean 忘了按行求均值），
    这条会红。
    """
    batch = make_batch(
        log_ratio=[[0.0] * 4, [0.0] * 4],
        advantages=[[1.0, 1.0, 1.0, 0.0], [3.0, 3.0, 0.0, 0.0]],
        mask=[[1.0, 1.0, 1.0, 0.0], [1.0, 1.0, 1.0, 0.0]],
    )

    seq = float(term(reduction="seq_mean").compute(batch)[0])
    tok = float(term(reduction="token_mean").compute(batch)[0])

    assert seq == pytest.approx(tok)


def test_seq_mean_does_not_divide_by_zero_on_an_all_padding_row():
    """全 padding 的行不该产生 NaN，也不该稀释均值。"""
    batch = make_batch(
        log_ratio=[[0.0] * 3, [0.0] * 3],
        advantages=[[1.0, 1.0, 1.0], [9.0, 9.0, 9.0]],
        mask=[[1.0, 1.0, 1.0], [0.0, 0.0, 0.0]],
    )

    for mode in REDUCTIONS:
        loss, _ = term(reduction=mode).compute(batch)
        assert torch.isfinite(loss), f"{mode} 在全 padding 行上得到了 {float(loss)}"


# =====================================================================
# 裁剪
# =====================================================================
def test_without_clipping_the_objective_is_the_plain_ratio_advantage_product():
    batch = make_batch(
        log_ratio=[[math.log(1.25), math.log(1.25)]],
        advantages=[[1.0, 1.0]],
        mask=[[1.0, 1.0]],
    )

    loss, metrics = term().compute(batch)

    assert -float(loss) == pytest.approx(1.25, rel=1e-6)
    assert metrics["clip_frac"] == 0.0, "不裁时裁剪比例必须上报为 0，而不是缺键"


def test_symmetric_clipping_pins_the_ratio_at_the_bound():
    batch = make_batch(
        log_ratio=[[math.log(1.25)]], advantages=[[1.0]], mask=[[1.0]]
    )

    loss, metrics = term(clip_eps=0.2).compute(batch)

    assert -float(loss) == pytest.approx(1.2, rel=1e-6)
    assert metrics["clip_frac"] == 1.0


def test_clip_higher_frees_what_symmetric_clipping_would_have_pinned():
    """DAPO 与 PPO 的差别**只是上下界**，不是另一套逻辑。

    ratio = 1.25、优势为正：

    - 对称 ε=0.2 -> 上界 1.2，梯度被钉在 1.2；
    - 非对称 (0.2, 0.28) -> 上界 1.28，1.25 落在界内，拿回未裁剪的 1.25。

    这就是 clip-higher：抬高上界，松开「低概率 token 的概率涨不上去」的束缚。
    注意下界两边都是 0.8 —— 只有上界动了。
    """
    batch = make_batch(
        log_ratio=[[math.log(1.25)]], advantages=[[1.0]], mask=[[1.0]]
    )

    pinned, pinned_m = term(clip_eps=0.2).compute(batch)
    freed, freed_m = term(clip_eps_low=0.2, clip_eps_high=0.28).compute(batch)
    unclipped, _ = term().compute(batch)

    assert -float(pinned) == pytest.approx(1.2, rel=1e-6)
    assert pinned_m["clip_frac"] == 1.0
    assert -float(freed) == pytest.approx(1.25, rel=1e-6)
    assert freed_m["clip_frac"] == 0.0, "抬高上界之后这个 token 不再被裁剪"
    assert float(freed) == pytest.approx(float(unclipped))


def test_the_min_picks_the_clipped_branch_for_negative_advantage():
    """``min`` 的**非对称性**就在这里，不需要另写一套逻辑。

    ratio = 0.5、优势为 **负**：未裁剪项是 ``0.5 × (−1) = −0.5``，
    裁剪项是 ``0.8 × (−1) = −0.8``。``min`` 取更负的那个 —— 于是
    「把负优势 token 的概率继续往下压」这个方向的梯度被**掐掉**了，
    这正是 PPO 想要的行为（不许一步走太远），但只有在 A < 0 时才生效。

    如果这里写成对 advantage 也裁剪的对称形式，取到的会是 −0.5，梯度会错。
    """
    batch = make_batch(
        log_ratio=[[math.log(0.5)]], advantages=[[-1.0]], mask=[[1.0]]
    )

    loss, metrics = term(clip_eps=0.2).compute(batch)

    assert -float(loss) == pytest.approx(-0.8, rel=1e-6)
    assert metrics["clip_frac"] == 1.0


def test_asymmetric_lower_bound_comes_from_clip_eps_low_not_clip_eps_high():
    """下界必须由 ``clip_eps_low`` 决定，不能被 high 顶替。

    ratio = 0.75、优势为负，配置 ``(low=0.2, high=0.28)``：

    - 正确：下界 = 1 − 0.2 = 0.8 -> 裁剪项 ``0.8 × (−1) = −0.8``，``min`` 取它
      -> 目标 −0.8，损失 +0.8；
    - 误用 high：下界 = 1 − 0.28 = 0.72 -> 0.75 落在界内 -> 目标 −0.75。

    这两个数必须能区分开。没有这条测试时，「下界误用 high」这个变异**不会被
    任何测试发现** —— 而它会让 DAPO 的下界悄悄变成 0.72。
    """
    batch = make_batch(
        log_ratio=[[math.log(0.75)]], advantages=[[-1.0]], mask=[[1.0]]
    )

    loss, metrics = term(clip_eps_low=0.2, clip_eps_high=0.28).compute(batch)

    assert float(loss) == pytest.approx(0.8, rel=1e-6)
    assert metrics["clip_frac"] == 1.0


def test_positive_advantage_is_not_clipped_on_the_low_side():
    """A > 0 且 ratio 低于下界时 ``min`` 取未裁剪项 —— 不干预。

    这一条与上一条合起来说明：``min`` 形式在每个方向上只掐一边。
    """
    batch = make_batch(
        log_ratio=[[math.log(0.5)]], advantages=[[1.0]], mask=[[1.0]]
    )

    loss, _ = term(clip_eps=0.2).compute(batch)

    assert -float(loss) == pytest.approx(0.5, rel=1e-6)


# =====================================================================
# 参数校验：启动时报错，不留到看曲线的时候
# =====================================================================
def test_symmetric_and_asymmetric_clipping_cannot_be_combined():
    with pytest.raises(ValueError, match="不能同时给"):
        PolicyGradientLoss(clip_eps=0.2, clip_eps_high=0.28)


def test_asymmetric_clipping_needs_both_bounds():
    with pytest.raises(ValueError, match="缺 clip_eps_high"):
        PolicyGradientLoss(clip_eps_low=0.2)
    with pytest.raises(ValueError, match="缺 clip_eps_low"):
        PolicyGradientLoss(clip_eps_high=0.28)


def test_negative_clip_bounds_are_rejected():
    with pytest.raises(ValueError, match="非负"):
        PolicyGradientLoss(clip_eps=-0.2)
    with pytest.raises(ValueError, match="非负"):
        PolicyGradientLoss(clip_eps_low=0.2, clip_eps_high=-0.1)


def test_unknown_reduction_lists_the_valid_ones():
    with pytest.raises(ValueError, match="token_mean"):
        PolicyGradientLoss(reduction="token-mean")   # 连字符 vs 下划线


# =====================================================================
# 与 ppo_clip 的关系
# =====================================================================
def test_ppo_clip_is_exactly_the_general_loss_with_ppo_defaults():
    """重构的后向兼容契约：逐位相等，不是近似相等。

    这条红了说明 ``configs/rl/ppo.yaml`` 的训练语义被改变了 ——
    那是一个必须显式确认的破坏性变更，不能悄悄发生。
    """
    batch = make_batch(
        log_ratio=[[0.223, -0.35, 0.05], [0.4, -0.9, 0.0]],
        advantages=[[1.0, -1.0, 0.5], [-2.0, 1.5, 0.0]],
        mask=[[1.0, 1.0, 1.0], [1.0, 1.0, 0.0]],
    )

    generic, generic_metrics = PolicyGradientLoss(
        clip_eps=0.2, reduction="token_mean"
    ).compute(batch)
    legacy, legacy_metrics = PPOClippedLoss(clip_eps=0.2).compute(batch)

    assert float(generic) == float(legacy)
    assert generic_metrics == legacy_metrics


def test_ppo_clip_keeps_its_own_metric_prefix():
    """指标前缀是 ``name()``，改名会让历史曲线断掉。"""
    assert PPOClippedLoss().name() == "ppo_clip"
    assert PolicyGradientLoss().name() == "policy_gradient"


def test_ppo_clip_rejects_the_general_knobs():
    """一个名字对应一组固定语义 —— 想调非对称裁剪请直接用 policy_gradient。

    多传一个键就炸，是这个仓库让配置可读的方式：``build`` 会把剩余键原样
    透传成构造参数，所以 YAML 里写错名字不会静默失效。
    """
    with pytest.raises(TypeError):
        PPOClippedLoss(clip_eps=0.2, clip_eps_high=0.28)


# =====================================================================
# 梯度：这一项真的在推动策略
# =====================================================================
def test_gradient_pushes_positive_advantage_tokens_up():
    """``∂L/∂curr_logprob = −adv · r / N`` —— 符号必须与优势相反。

    优势为正的 token 梯度为负 -> 梯度下降会抬高它的 logprob。
    如果 ``min`` 或 mask 写反了，这一步的符号会翻过来，而 loss 曲线
    看起来仍然下降（因为它在优化一个错误的目标）。
    """
    batch = make_batch(
        log_ratio=[[0.1, -0.2, 0.3]],
        advantages=[[2.0, -1.0, 0.5]],
        mask=[[1.0, 1.0, 1.0]],
        grad=True,
    )
    loss, _ = term(clip_eps=0.2).compute(batch)
    loss.backward()

    grad = batch[F.CURR_LOGPROBS].grad
    advantages = batch[F.ADVANTAGES]

    assert grad is not None
    assert torch.isfinite(grad).all()
    assert (grad * advantages <= 1e-7).all(), (
        f"梯度方向与优势同号了：grad={grad.tolist()} adv={advantages.tolist()}"
    )


def test_gradient_is_masked_out_on_prompt_positions():
    """prompt 位置的梯度必须精确为 0，不能只是「很小」。"""
    batch = make_batch(
        log_ratio=[[0.1, 0.2, 0.3]],
        advantages=[[1.0, 1.0, 1.0]],
        mask=[[0.0, 1.0, 1.0]],
        grad=True,
    )
    loss, _ = term().compute(batch)
    loss.backward()

    assert batch[F.CURR_LOGPROBS].grad[0, 0].item() == 0.0


# =====================================================================
# 指标
# =====================================================================
def test_metric_keys_are_identical_across_every_configuration():
    """指标键在所有配置间保持一致 —— 曲线才能叠着看。

    这条防的是「只在裁剪分支里加了一个指标」：那种情况下两边的曲线
    键集不同，看板会以为某条线坏了，而实际上只是键不存在。
    """
    batch = make_batch(
        log_ratio=[[0.223, -0.35]], advantages=[[1.0, -1.0]], mask=[[1.0, 1.0]]
    )

    key_sets = {
        frozenset(term().compute(batch)[1]),
        frozenset(term(clip_eps=0.2).compute(batch)[1]),
        frozenset(term(clip_eps_low=0.2, clip_eps_high=0.28).compute(batch)[1]),
        frozenset(term(reduction="token_mean").compute(batch)[1]),
        frozenset(term(reduction="seq_sum").compute(batch)[1]),
    }

    assert len(key_sets) == 1, f"指标键不一致：{key_sets}"


def test_mean_seq_len_reports_the_real_response_length():
    batch = make_batch(
        log_ratio=[[0.0] * 5, [0.0] * 5],
        advantages=[[1.0] * 5, [1.0] * 5],
        mask=[[1.0, 1.0, 1.0, 0.0, 0.0], [1.0, 1.0, 0.0, 0.0, 0.0]],
    )

    _, metrics = term().compute(batch)

    assert metrics["mean_seq_len"] == pytest.approx(2.5)


def test_approx_kl_is_never_negative():
    """k3 估计量恒非负 —— 这是它比 ``E[-log r]`` 更适合上监控曲线的原因。"""
    batch = make_batch(
        log_ratio=[[0.3, -0.3, 0.0, 0.7]],
        advantages=[[1.0, 1.0, 1.0, 1.0]],
        mask=[[1.0, 1.0, 1.0, 1.0]],
    )

    _, metrics = term().compute(batch)

    assert metrics["approx_kl"] >= 0.0
