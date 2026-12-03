"""GSPO：裁剪的单位是「序列」，不是「token」。

地基是头两条测试。它们存在的唯一理由，是把三个长得很像、量级却完全不同的
东西分清楚 —— 这是本文件唯一容易搞混的地方：

=================  ==========================  ==========================
量                 定义                        量级
=================  ==========================  ==========================
``r_t``            逐 token ratio              ``O(1)``
``R = Π_t r_t``    **未归一化**序列权重         ``O(1)^{|y|}``，随长度爆炸
``s = R^{1/|y|}``  序列比值（几何平均）          ``O(1)`` —— GSPO 裁的是它
=================  ==========================  ==========================

``test_token_level_clipping_cannot_see_the_sequence_ratio`` 说的是：逐 token
裁剪只看 ``r_t``，所以对 ``R`` 完全无感（512 个 1.01 逐个都在界内，``R`` 却
是 163）。``test_token_clipping_fires_on_a_spike_the_sequence_view_absorbs``
是反方向：一个 token 炸了 5 倍时逐 token 裁剪会开火，而序列视角把它平均掉了。

两个方向合起来，才是「粒度不同」这句话的全部含义。只有一条的话，很容易
被读成「GSPO 裁得更狠」或「GSPO 裁得更松」—— 两者都不是重点。
"""

from __future__ import annotations

import math

import pytest
import torch

from core import interfaces as F
from core.batch import Batch
from core.registry import get

from components.losses.gspo import GSPOLoss
from components.losses.policy_gradient import PolicyGradientLoss


def make_batch(seq_log_ratios, lengths, advantages, *, grad: bool = False) -> Batch:
    """按序列构造批次：``seq_log_ratios[i]`` 是该序列逐 token 对数比的恒定值。

    于是 ``s_i = exp(seq_log_ratios[i])``，且每个 token 的 ``r_t`` 都等于
    ``s_i``。``lengths[i]`` 是它的 response token 数。

    **它构造不出 ``r_t`` 与 ``s_i`` 不同的样本** —— 恒定值下两者必然相等。
    所以它适合测归约、裁剪边界、参数、梯度；要证明 GSPO 与逐 token 裁剪
    看的不是同一个量，必须用 ``make_skewed_batch`` 让逐 token 的对数比
    参差不齐。
    """
    b = len(seq_log_ratios)
    length = max(lengths)
    mask = torch.zeros(b, length)
    log_ratio = torch.zeros(b, length)
    for row, (value, n) in enumerate(zip(seq_log_ratios, lengths)):
        mask[row, :n] = 1.0
        log_ratio[row, :n] = value

    curr = log_ratio.clone()
    if grad:
        curr.requires_grad_(True)
    return Batch(
        tensors={
            F.CURR_LOGPROBS: curr,                    # ℓ = curr − ref
            F.ROLLOUT_LOGPROBS: torch.zeros_like(log_ratio),
            F.ADVANTAGES: torch.tensor([[a] * length for a in advantages]),
            F.RESPONSE_MASK: mask,
        }
    )


def make_skewed_batch(mask, log_ratio, advantages) -> Batch:
    """完全手动：``log_ratio`` 逐 token 给定。"""
    return Batch(
        tensors={
            F.CURR_LOGPROBS: torch.tensor(log_ratio, dtype=torch.float32),
            F.ROLLOUT_LOGPROBS: torch.zeros(len(mask), len(mask[0])),
            F.ADVANTAGES: torch.tensor(advantages, dtype=torch.float32),
            F.RESPONSE_MASK: torch.tensor(mask, dtype=torch.float32),
        }
    )


# =====================================================================
# 地基：逐 token 裁剪看不见序列比值
# =====================================================================
def test_token_level_clipping_cannot_see_the_sequence_ratio():
    """每个 token 的 ratio 都是 1.01，逐 token 裁剪却一个 token 都不裁。

    构造：一条 512 token 的 response，每个 token 的 ``r_t = 1.01``。

    - 逐 token 视角：``|1.01 − 1| = 0.01 < ε = 0.2`` -> **一个 token 都不裁**；
    - 但真正乘在序列奖励上的是 ``R = Π_t r_t = 1.01^512 ≈ 163``。

    这就是「管不住」的确切含义：``clip_frac == 0`` 与 ``R ≈ 163`` 同时成立，
    而两者描述的是同一个 batch。

    关于两个 ε 的**尺度**：GSPO 裁的是 ``s = R^{1/512} = 1.01``，所以这里
    必须用论文的 ``3e-4`` 才能看到它开火。``3e-4`` 和 ``0.2`` 不在同一个
    尺度上，大小不可直接比较 —— 这条测试要说的是**看的是哪个量**，
    不是「谁裁得更狠」。前半段（``clip_frac == 0`` 与 ``R``）与 ε 无关，
    是这条测试真正的地基。
    """
    n = 512
    per_token = 1.01
    batch = make_skewed_batch(
        mask=[[1.0] * n],
        log_ratio=[[math.log(per_token)] * n],
        advantages=[[1.0] * n],
    )

    _, pg_metrics = PolicyGradientLoss(clip_eps=0.2, reduction="token_mean").compute(
        batch
    )
    _, gspo_metrics = GSPOLoss(clip_eps=3e-4).compute(batch)

    # 逐 token 裁剪：口径内一个越界的都没有。
    assert pg_metrics["clip_frac"] == 0.0
    assert gspo_metrics["max_token_ratio"] == pytest.approx(per_token, rel=1e-6)

    # 而未归一化的序列权重已经飞出天际 —— 逐 token 裁剪对此完全无感。
    assert per_token**n == pytest.approx(163.0, rel=0.05)

    # GSPO 的 s 是 R 的长度归一化版本，回到 1.01；ε 放在这个尺度上就能看见
    # 「整条序列一致地偏了 1%」这件事。
    assert gspo_metrics["max_seq_ratio"] == pytest.approx(per_token, rel=1e-6)
    assert gspo_metrics["seq_clip_frac"] == 1.0


def test_token_clipping_fires_on_a_spike_the_sequence_view_absorbs():
    """反方向：粒度差异不是「谁更严」。

    16 个 token 里只有 1 个炸了 5 倍，其余 15 个的 ratio 恰好是 1。

    - 逐 token 视角：``r = 5 > 1.2`` -> 这个 token 被裁（``clip_frac = 1/16``）；
    - 序列视角：``s = 5^{1/16} = 1.105 < 1.2`` -> 整条序列**不裁**。

    同样的 ε，两边给出相反的判断。所以「序列级裁剪」既不是更严也不是更松，
    它看的是另一个量 —— 一条序列整体漂移了多少，而不是单个 token 抖了多少。

    **最后那条 loss 断言是这条测试的承重墙。** 前三条都只看指标，而一个
    「逐 token 裁剪 + 序列级归约」的错误实现能把它们全部满足：它的
    ``max_seq_ratio`` 与 ``seq_clip_frac`` 是照序列比值算的，只是 objective
    那一行走了 token 级。那种实现下 loss 是
    ``(min(5, 1.2) + 15×1)/16 = 1.0125``，而正确的 GSPO 是 ``1.10517``。
    只有断言数值才能把两者分开 —— 指标可以照抄，objective 抄不了。
    """
    n = 16
    batch = make_skewed_batch(
        mask=[[1.0] * n],
        log_ratio=[[math.log(5.0)] + [0.0] * (n - 1)],
        advantages=[[1.0] * n],
    )

    _, pg_metrics = PolicyGradientLoss(clip_eps=0.2, reduction="token_mean").compute(
        batch
    )
    loss, gspo_metrics = GSPOLoss(clip_eps=0.2).compute(batch)

    assert pg_metrics["clip_frac"] == pytest.approx(1.0 / n, rel=1e-6)
    assert gspo_metrics["max_seq_ratio"] == pytest.approx(5.0 ** (1.0 / n), rel=1e-6)
    assert gspo_metrics["seq_clip_frac"] == 0.0

    # 整条序列不裁 -> 目标就是 s 本身，一处都没有被 1.2 钉住。
    assert -float(loss) == pytest.approx(5.0 ** (1.0 / n), rel=1e-6)
    # 逐 token 裁剪会给出的那个数（1.2 与 1.0 的加权平均）必须是错的。
    assert -float(loss) != pytest.approx((1.2 + (n - 1) * 1.0) / n, rel=1e-3)


def test_the_sequence_ratio_is_the_geometric_mean_of_token_ratios():
    """``s = exp(mean_t log r_t)``，不是逐 token ratio 的算术平均。

    取 ``r = [1.0, 4.0]``：几何平均 = 2，算术平均 = 2.5。
    两者不等，所以这条能区分实现。
    """
    batch = make_skewed_batch(
        mask=[[1.0, 1.0]],
        log_ratio=[[0.0, math.log(4.0)]],
        advantages=[[1.0, 1.0]],
    )

    _, metrics = GSPOLoss(clip_eps=10.0).compute(batch)

    assert metrics["max_seq_ratio"] == pytest.approx(2.0, rel=1e-6)
    assert metrics["max_seq_ratio"] != pytest.approx(2.5, rel=1e-3)


def test_a_long_sequence_does_not_overflow():
    """先平均再取 exp —— 连乘会在 512 个 token 上直接溢出成 inf。"""
    n = 4096
    batch = make_skewed_batch(
        mask=[[1.0] * n],
        log_ratio=[[0.5] * n],
        advantages=[[1.0] * n],
    )

    loss, metrics = GSPOLoss(clip_eps=0.2).compute(batch)

    assert torch.isfinite(loss)
    # 0.5 是逐 token 的对数比，取平均之后仍是 0.5 -> s = e^0.5
    assert metrics["max_seq_ratio"] == pytest.approx(math.exp(0.5), rel=1e-5)


# =====================================================================
# padding 不变性
# =====================================================================
def test_the_sequence_ratio_is_invariant_to_padding():
    """同一批内容、不同的 padding 宽度，结果必须逐位相同。

    这条抓的是「把 padding 位置的 0 算进平均」这类分母错误 —— 那种写法在
    padded 张量上算得出来、也不报错，只是每条序列的 s_i 都被拉低一点。
    """
    n = 4
    # seq_log_ratios 是**每条序列一个标量**（不是每个 token 一个），
    # 传成 [[-1.0], [-1.0]] 会在赋值时抛 TypeError。
    tight = make_batch([-1.0, -1.0], lengths=[n, n], advantages=[1.0, 1.0])
    padded = make_skewed_batch(
        mask=[[1.0] * n + [0.0] * (2 * n)] * 2,
        log_ratio=[[-1.0] * n + [0.0] * (2 * n)] * 2,
        advantages=[[1.0] * n + [0.0] * (2 * n)] * 2,
    )

    _, tight_metrics = GSPOLoss(clip_eps=0.2).compute(tight)
    _, padded_metrics = GSPOLoss(clip_eps=0.2).compute(padded)

    assert padded_metrics["max_seq_ratio"] == pytest.approx(
        tight_metrics["max_seq_ratio"], rel=1e-6
    )
    assert padded_metrics["mean_seq_len"] == pytest.approx(tight_metrics["mean_seq_len"])


# =====================================================================
# 优势必须是序列级的
# =====================================================================
def test_gae_style_token_advantages_are_rejected():
    """逐 token 的优势会让算法悄悄变成另一个东西 —— 必须报错。

    本框架的 advantage 契约统一写 ``[B, L]``，所以 GSPO 要自己把它还原成
    ``[B]``。如果优势本来就不是序列级的（比如配成了 gae），这个还原会把它
    压成一个平均值，损失照样算得出来、曲线照样好看。
    """
    batch = make_skewed_batch(
        mask=[[1.0, 1.0, 1.0]],
        log_ratio=[[0.1, 0.1, 0.1]],
        advantages=[[1.0, -2.0, 3.0]],        # 序列内部不一致
    )

    with pytest.raises(ValueError, match="序列级"):
        GSPOLoss().compute(batch)


def test_constant_within_a_sequence_is_accepted():
    """``broadcast`` 写出来的优势在每个 response token 上取值相同 —— 正常路径。"""
    batch = make_skewed_batch(
        mask=[[1.0, 1.0, 0.0]],
        log_ratio=[[0.1, 0.1, 0.0]],
        advantages=[[2.0, 2.0, 0.0]],
    )

    loss, _ = GSPOLoss().compute(batch)

    assert torch.isfinite(loss)


def test_context_around_padding_difference_is_tolerated():
    """序列内的微小差异（浮点误差级）不该被当成「配错了 advantage」。

    这条是上一条的反向保险：检查太严会让正常配置在真机上随机失败。
    """
    batch = make_skewed_batch(
        mask=[[1.0, 1.0]],
        log_ratio=[[0.1, 0.1]],
        advantages=[[2.0, 2.0 + 1e-7]],
    )

    loss, _ = GSPOLoss().compute(batch)

    assert torch.isfinite(loss)


# =====================================================================
# 裁剪语义
# =====================================================================
def test_the_sequence_ratio_is_clipped_once():
    """``s = 3``、优势为正 -> 目标被钉在 ``1 + ε``。

    序列级裁剪的直接含义：整条序列对这个损失的贡献上限是 ``(1+ε)·A``，
    而不是「|y_i| 个 token 各自贡献 (1+ε)·A」。
    """
    batch = make_batch(
        seq_log_ratios=[math.log(3.0)], lengths=[8], advantages=[1.0]
    )

    loss, metrics = GSPOLoss(clip_eps=0.2).compute(batch)

    assert -float(loss) == pytest.approx(1.2, rel=1e-6)
    assert metrics["seq_clip_frac"] == 1.0


def test_no_intervention_when_the_sequence_ratio_is_inside_the_band():
    batch = make_batch(
        seq_log_ratios=[math.log(1.1)], lengths=[8], advantages=[1.0]
    )

    loss, metrics = GSPOLoss(clip_eps=0.2).compute(batch)

    assert -float(loss) == pytest.approx(1.1, rel=1e-6)
    assert metrics["seq_clip_frac"] == 0.0


def test_the_min_picks_the_clipped_branch_for_negative_advantage():
    """与 ``policy_gradient`` 同样的 ``min`` 非对称性，只是作用在序列级。

    ``s = 0.5``、优势为负：未裁剪项 ``0.5 × (−1) = −0.5``，
    裁剪项 ``0.8 × (−1) = −0.8``，``min`` 取更负的那个。
    """
    batch = make_batch(
        seq_log_ratios=[math.log(0.5)], lengths=[4], advantages=[-1.0]
    )

    loss, _ = GSPOLoss(clip_eps=0.2).compute(batch)

    assert float(loss) == pytest.approx(0.8, rel=1e-6)


def test_the_loss_is_the_mean_over_sequences_not_over_tokens():
    """两条序列、长度 1 与 9，同一个 s —— 序列级归约下它们等权。

    序列级归约是 GSPO「与长度无关」这个主张的实现处。若误写成按 token 归约，
    短序列那条的权重会掉到 1/10，这条测试立刻变红。
    """
    batch = make_batch(
        seq_log_ratios=[math.log(1.0), math.log(1.0)],
        lengths=[1, 9],
        advantages=[2.0, 0.0],
    )

    loss, metrics = GSPOLoss(clip_eps=0.2).compute(batch)

    # 序列级： (1·2 + 1·0)/2 = 1
    # 按 token： (1·2 + 9·0)/10 = 0.2
    assert -float(loss) == pytest.approx(1.0, rel=1e-6)
    assert metrics["mean_seq_len"] == pytest.approx(5.0)


def test_an_all_padding_row_does_not_poison_the_reduction():
    """全 padding 的行不该稀释均值。

    期望值是 ``exp(0.1)`` 而**不是** 1.0 —— 有效那一行的 ``s = exp(0.1)``，
    优势为 1，所以它单独决定了整个 loss。如果归约忘了数「有几个有效行」，
    分母会变成 2，结果掉到 ``exp(0.1)/2``。

    这里显式用 ``clip_eps=0.2``：默认的 ``3e-4`` 会把 ``s = 1.105`` 裁到
    ``1.0003``，那样这条测试就不再是在测归约，而是在测裁剪了。
    """
    batch = make_skewed_batch(
        mask=[[1.0, 1.0], [0.0, 0.0]],
        log_ratio=[[0.1, 0.1], [0.0, 0.0]],
        advantages=[[1.0, 1.0], [0.0, 0.0]],
    )

    loss, _ = GSPOLoss(clip_eps=0.2).compute(batch)

    assert torch.isfinite(loss)
    assert -float(loss) == pytest.approx(math.exp(0.1), rel=1e-6)


# =====================================================================
# 参数、注册、梯度
# =====================================================================
def test_the_paper_default_epsilon_is_much_smaller_than_ppo():
    """GSPO 的 ε 量级是 3e-4，不是 0.2 —— 因为裁剪单位变了，尺度也变了。

    这条防的是「照抄 PPO 的 0.2」：0.2 在序列级几乎等于不裁。
    """
    assert GSPOLoss().clip_eps == pytest.approx(3e-4)


def test_negative_clip_eps_is_rejected():
    with pytest.raises(ValueError, match="非负"):
        GSPOLoss(clip_eps=-0.1)


def test_gspo_is_registered_and_named():
    assert get("loss", "gspo") is GSPOLoss
    assert GSPOLoss().name() == "gspo"


def test_gradient_flows_through_curr_logprobs():
    """梯度必须真的到达 ``curr_logprobs``，且方向与优势相反。"""
    batch = make_batch(
        seq_log_ratios=[0.1, -0.1], lengths=[4, 4], advantages=[2.0, -1.0], grad=True
    )

    loss, _ = GSPOLoss(clip_eps=0.2).compute(batch)
    loss.backward()

    grad = batch[F.CURR_LOGPROBS].grad
    assert grad is not None
    assert torch.isfinite(grad).all()
    # 优势为正的那条，梯度为负（梯度下降抬高它的 logprob）
    assert grad[0, :4].max() < 0
    # 优势为负的那条，梯度为正
    assert grad[1, :4].min() > 0


def test_gradient_is_zero_on_prompt_positions():
    """prompt 位置不参与归约，梯度必须**精确**为 0。

    这里不能借 ``make_batch`` —— 它不给 prompt 列。而且 prompt 位置的
    ``log_ratio`` 特意设成 0.7（非零）：如果只断言「等于 0 的地方梯度是 0」，
    那么一个忘了乘 mask、只是碰巧这里的输入是 0 的实现也能通过。
    非零输入 + 精确为 0 的梯度，才唯一地说明 mask 真的进了分母。
    """
    batch = make_skewed_batch(
        mask=[[0.0, 0.0, 1.0, 1.0]],
        log_ratio=[[0.7, 0.7, 0.1, 0.1]],
        advantages=[[0.0, 0.0, 1.0, 1.0]],
    )
    batch[F.CURR_LOGPROBS].requires_grad_(True)

    loss, _ = GSPOLoss(clip_eps=0.2).compute(batch)
    loss.backward()

    grad = batch[F.CURR_LOGPROBS].grad
    assert grad is not None
    assert torch.all(grad[0, :2] == 0.0), "prompt 位置的梯度必须精确为 0"
    assert torch.any(grad[0, 2:] != 0.0), "response 位置的梯度不该是 0"
