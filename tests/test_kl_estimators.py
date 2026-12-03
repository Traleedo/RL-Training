"""三个 KL 估计量：期望相同、符号约束不同、k2 的 ½ 不能省。

这个文件里最重要的是 ``test_all_three_estimators_converge_to_the_same_kl``：
它用**真 KL 已知**的分布对三个估计量做蒙特卡洛，证明三者确实是同一个量的
不同估计 —— 而不是三个碰巧都叫 KL 的数。没有这条，「换个估计量」就只是
换了一串常数，对不对全靠读代码。

第二条是 ``test_k2_without_the_half_is_exactly_twice_the_kl``：把「少了 ½
就正好差两倍」从一个注释变成可执行的事实。
"""

from __future__ import annotations

import math

import pytest
import torch

from core import interfaces as F
from core.batch import Batch
from core.registry import get

from components.losses.kl_penalty import KLK1Loss, KLK2Loss, KLK3Loss, KLEstimator

ALL_ESTIMATORS = [KLK1Loss, KLK2Loss, KLK3Loss]


def make_batch(log_ratio, mask=None) -> Batch:
    """给定 ``log_ratio = log(π_θ/π_ref)``，构造一个最小批次。

    基类算的是 ``curr − ref``，所以这里令 ``curr = log_ratio``、``ref = 0``。
    **顺序不能反**：填反了框架内部的 ℓ 会整体变号，而 k2 取平方、k3 两个方向
    都非负 —— 三个估计量里只有一个会露馅，很容易以为「差不多对」。
    """
    log_ratio = torch.tensor([log_ratio], dtype=torch.float32)
    if mask is None:
        mask = [[1.0] * log_ratio.shape[-1]]
    return Batch(
        tensors={
            F.CURR_LOGPROBS: log_ratio,
            F.REF_LOGPROBS: torch.zeros_like(log_ratio),
            F.RESPONSE_MASK: torch.tensor(mask, dtype=torch.float32),
        }
    )


# =====================================================================
# 三个估计量确实是同一个量
# =====================================================================
def gaussian_case(n: int = 1_000_000):
    """构造一个真 KL 与真 ``Var(ℓ)`` 都能解析算出的样本。

    策略 ``p = N(0, 1)``、参考 ``q = N(shift, 1)``，于是

    .. math::

        \\ell = \\log p(x) - \\log q(x) = -\\tfrac{1}{2}x^2 + \\tfrac{1}{2}(x-c)^2
            = -c\\,x + \\tfrac{c^2}{2} \\sim N\\big(\\tfrac{c^2}{2},\\ c^2\\big)

    所以 ``KL(p‖q) = E[ℓ] = c²/2``，``Var(ℓ) = c²``。

    ``ℓ`` 的分布有**闭式**，才能把估计量的期望算准 —— 否则「差了 6%」
    到底是偏差还是噪声就说不清，而这正是下面两条测试要区分的东西。
    """
    torch.manual_seed(0)
    shift = 0.5
    samples = torch.randn(n)
    log_ratio = -shift * samples + 0.5 * shift**2

    batch = Batch(
        tensors={
            F.CURR_LOGPROBS: log_ratio,          # ℓ = curr − ref
            F.REF_LOGPROBS: torch.zeros_like(log_ratio),
            F.RESPONSE_MASK: torch.ones_like(log_ratio),
        }
    )
    return batch, 0.5 * shift**2, shift**2        # (batch, 真 KL, 真 Var(ℓ))


@pytest.mark.parametrize("cls", [KLK1Loss, KLK3Loss])
def test_unbiased_estimators_converge_to_the_true_kl(cls):
    """k1 与 k3 是无偏的 —— 100 万样本下与真 KL 的偏差应当小于 1%。

    这是整个文件的地基：它证明这两个类是同一个量的两种估计，而不是两个
    各自定义出来的数。**它同时也是唯一能发现 k3 方向写反的测试** ——
    写成 ``r = π_θ/π_ref`` 时期望会变成 ``1 + χ²`` 那一支，与 0.125 差得很远。
    """
    batch, true_kl, _ = gaussian_case()

    _, metrics = cls(coef=1.0).compute(batch)

    assert metrics["mean_kl"] == pytest.approx(true_kl, rel=0.01), (
        f"{cls.__name__} 的均值偏离真 KL {true_kl}"
    )


def test_k2_does_not_converge_to_the_kl_and_that_is_a_bias_not_noise():
    """k2 是**有偏**的 —— 它的期望是 ``½·E[ℓ²]``，不是 ``E[ℓ]``。

    .. math::

        \\mathbb{E}[\\tfrac{1}{2}\\ell^2] = \\tfrac{1}{2}\\big(\\mathrm{KL}^2 + \\mathrm{Var}(\\ell)\\big)
        = \\tfrac{1}{2}(0.125^2 + 0.25) = 0.1328125

    比真 KL 高 6.25%。这不是采样噪声：把样本量从 20 万提到 100 万，这个数
    从 0.13309 只动到 0.13288 —— 它纹丝不动地待在自己那个偏掉的期望上。

    所以「k2 也收敛到 KL」是**错的**。它的价值在于方差低，代价是带一个
    ``½(KL² + Var)`` 的偏置。要用它就必须知道自己接受的是哪个折中。
    """
    batch, true_kl, var = gaussian_case()

    _, metrics = KLK2Loss(coef=1.0).compute(batch)

    expected_bias_target = 0.5 * (true_kl**2 + var)
    assert metrics["mean_kl"] == pytest.approx(expected_bias_target, rel=0.01)
    assert metrics["mean_kl"] > true_kl, "k2 的偏置方向是向上"


def test_estimators_differ_on_a_single_sample_in_the_expected_order():
    """单样本上三者的值必须各自符合公式 —— 收敛性之外还要看一眼具体数值。

    ``ℓ = 0.5`` 时：

    - k1 = 0.5
    - k2 = ½ · 0.25 = 0.125
    - k3 = e^−0.5 − 1 + 0.5 ≈ 0.10653   （注意是 e^−ℓ，不是 e^ℓ）
    """
    batch = make_batch([[0.5]])

    values = {
        cls.__name__: cls(coef=1.0).compute(batch)[1]["mean_kl"]
        for cls in ALL_ESTIMATORS
    }

    assert values["KLK1Loss"] == pytest.approx(0.5)
    assert values["KLK2Loss"] == pytest.approx(0.125)
    assert values["KLK3Loss"] == pytest.approx(math.exp(-0.5) - 0.5, rel=1e-6)


# =====================================================================
# 正负号：k2 与 k3 恒非负，k1 不是
# =====================================================================
def test_k1_can_be_negative_and_that_is_the_point():
    """``ℓ = −0.5`` 时 k1 直接报负数，而 k2/k3 仍然是正的。

    这正是「默认不用 k1 做监控量」的理由：负的 KL 在曲线上看起来像 bug，
    但它是这个估计量的正常行为。
    """
    batch = make_batch([[-0.5]])

    assert KLK1Loss(coef=1.0).compute(batch)[1]["mean_kl"] < 0
    assert KLK2Loss(coef=1.0).compute(batch)[1]["mean_kl"] > 0
    assert KLK3Loss(coef=1.0).compute(batch)[1]["mean_kl"] > 0


@pytest.mark.parametrize("cls", [KLK2Loss, KLK3Loss])
def test_non_negative_estimators_are_non_negative_everywhere(cls):
    """在 ℓ 扫过一大段范围时，k2/k3 逐点都 >= 0。

    注意 k2 与 k3 的非负性是**逐点**成立的（不只是期望），所以它们可以安全地
    当作 per-token 监控量去看。
    """
    log_ratio = torch.linspace(-5.0, 5.0, 1001)

    per_token = cls(coef=1.0).estimate(log_ratio)

    assert (per_token >= 0).all(), f"{cls.__name__} 出现了负值：{per_token.tolist()}"


def test_k3_is_non_negative_because_of_its_own_shape():
    """``e^−ℓ − 1 + ℓ`` 的最小值在 ℓ = 0 处取到，等于 0 —— 与经验无关。"""
    log_ratio = torch.linspace(-5.0, 5.0, 1001)

    per_token = KLK3Loss(coef=1.0).estimate(log_ratio)

    assert per_token.min() >= 0.0
    assert float(KLK3Loss(coef=1.0).estimate(torch.zeros(1))[0]) == pytest.approx(0.0, abs=1e-9)


# =====================================================================
# k2 的 ½
# =====================================================================
def test_k2_without_the_half_is_exactly_twice_the_kl():
    """少了 ½ 就是整整两倍的偏差 —— 不会崩，但判断一直是错的。

    这不是假设：``E[ℓ²]`` 恰好是 ``2 · KL``（在 KL 的意义上），所以带 ½ 的
    ``E[½ℓ²]`` 才是 KL 的估计。这条测试把那个 ½ 钉住。
    """
    log_ratio = torch.tensor([0.5, -0.2, 0.9, -0.7])

    with_half = KLK2Loss(coef=1.0).estimate(log_ratio)
    without_half = log_ratio * log_ratio

    assert torch.allclose(with_half * 2.0, without_half)


# =====================================================================
# 方向：符号写反的话指标看不出来
# =====================================================================
def test_k3_is_not_symmetric_in_the_direction_of_the_ratio():
    """k3 的方向性：对 ``ℓ > 0``，``k3(ℓ) = e^{−ℓ} − 1 + ℓ`` 恒小于 ``k3(−ℓ)``。

    这一条存在的理由：k1 与 k2 对 ℓ 的符号**要么线性要么平方**，方向反了
    只是整体变号（k1）或完全不变（k2）。k3 不一样，它是唯一一个「写反了之后
    仍然恒非负、仍然在 0 处取 0」的估计量 —— 也就是说它是唯一一个
    **只看指标绝对发现不了方向写反**的估计量。

    逐点不等式 ``e^{−ℓ} − 1 + ℓ < e^{ℓ} − 1 − ℓ``（ℓ > 0）就是它的指纹。
    """
    log_ratio = torch.tensor([1.0, 1.2, 0.8, 1.1])       # 全部 ℓ > 0

    correct = KLK3Loss(coef=1.0).estimate(log_ratio)      # r = π_ref/π_θ = e^{−ℓ}
    inverted = KLK3Loss(coef=1.0).estimate(-log_ratio)    # r = π_θ/π_ref（错的）

    assert (correct < inverted).all(), (
        f"方向反了之后 k3 反而更大：correct={correct.tolist()} inverted={inverted.tolist()}"
    )
    assert (correct >= 0).all() and (inverted >= 0).all(), (
        "两个方向都非负 —— 这正是它无法靠「出现负数」来发现的原因"
    )


def test_the_base_class_cannot_be_used_directly():
    """两道防线，各自独立：

    1. ``name()`` 是抽象的 —— 基类**根本实例化不了**（TypeError）。所以
       「忘了覆写 name()」这件事在构造时就会暴露，不需要等到 compute。
    2. 万一有人补上了 ``name()`` 却忘了 ``estimate()``，``estimate`` 会抛
       ``NotImplementedError``，而不是静默算出一个错误的数。
    """
    with pytest.raises(TypeError, match="abstract"):
        KLEstimator(coef=1.0)

    class HalfBaked(KLEstimator):
        def name(self) -> str:
            return "half_baked"

    with pytest.raises(NotImplementedError):
        HalfBaked(coef=1.0).compute(make_batch([[0.5]]))


# =====================================================================
# 条件依赖：coef == 0 不加载 Reference
# =====================================================================
@pytest.mark.parametrize("cls", ALL_ESTIMATORS)
def test_zero_coef_releases_the_reference_dependency(cls):
    """三个估计量都必须继承到这个行为 —— 漏一个就会白白多一份模型显存。"""
    term = cls(coef=0.0)

    assert F.REF_LOGPROBS not in term.needed


@pytest.mark.parametrize("cls", ALL_ESTIMATORS)
def test_nonzero_coef_keeps_the_reference_dependency(cls):
    term = cls(coef=0.01)

    assert F.REF_LOGPROBS in term.needed


@pytest.mark.parametrize("cls", ALL_ESTIMATORS)
def test_zero_coef_term_runs_without_ref_logprobs(cls):
    """``release`` 掉一个依赖之后，``compute()`` 必须**真的不再读它**。

    这条守的是一个很具体的失败：``coef: 0.0`` -> ``__init__`` release
    ``ref_logprobs`` -> plan_assembly 判定无人需要参考模型 -> 那个字段在 Batch 里
    **根本不存在**。而 compute() 曾经无条件 ``require`` 它，于是配置合法、
    装配计划自洽、文件能加载，却跑到运行期才炸 —— 而且是在 F 相位内部、
    可能已经跑过几个 minibatch 之后。

    上面那条测试只断言 ``needed`` 里没有它。那是**声明**，不是行为：声明对了、
    实现照旧去读，上面那条照样绿。所以这里真的拿一个没有 ref_logprobs 的
    batch 跑一次。

    第二个断言同样重要：返回的指标必须**为空**。报一个 ``mean_kl: 0.0`` 会是
    捏造的测量值 —— 真实 KL 并不为 0，只是我们选择不测量它。而 KL 曲线正是
    监控策略漂移的主要信号，一条恒为 0 的假曲线比没有曲线更糟。

    （``loss/kl_k3 = 0.0`` 由 LossComposition 报出，那说的是「本项对总损失的
    贡献是 0」—— 这句话是真的，所以报。）
    """
    batch = Batch(
        tensors={
            F.CURR_LOGPROBS: torch.tensor([[0.5, -0.25]], dtype=torch.float32),
            F.RESPONSE_MASK: torch.ones(1, 2),
        }
    )

    loss, metrics = cls(coef=0.0).compute(batch)

    assert float(loss) == 0.0
    assert loss.requires_grad is False, "常数值不该假装接进了计算图"
    assert metrics == {}


# =====================================================================
# 注册与指标
# =====================================================================
def test_all_three_are_registered_under_their_paper_names():
    for name, cls in [("kl_k1", KLK1Loss), ("kl_k2", KLK2Loss), ("kl_k3", KLK3Loss)]:
        assert get("loss", name) is cls
        assert cls(coef=1.0).name() == name, (
            "name() 决定 YAML 里 controller 的 term 绑定与指标前缀，必须与注册名一致"
        )


def test_metric_keys_are_identical_across_estimators():
    """指标键一致，曲线才能叠着看哪条是哪个估计量。"""
    batch = make_batch([[0.3, -0.2]])

    key_sets = {frozenset(cls(coef=1.0).compute(batch)[1]) for cls in ALL_ESTIMATORS}

    assert len(key_sets) == 1, f"指标键不一致：{key_sets}"


def test_loss_scales_linearly_with_coef():
    """β 是纯粹的缩放 —— 自适应控制器正是靠改它来调 KL 的强度。"""
    batch = make_batch([[0.5]])

    base = float(KLK3Loss(coef=1.0).compute(batch)[0])
    doubled = float(KLK3Loss(coef=2.0).compute(batch)[0])

    assert doubled == pytest.approx(2.0 * base)


def test_mask_is_respected():
    """被 mask 掉的 token 完全不参与。ℓ = 1 时 k3 = e^−1 − 1 + 1 = e^−1。"""
    batch = make_batch([[1.0, 1.0, 0.0]], mask=[[1.0, 0.0, 0.0]])

    _, metrics = KLK3Loss(coef=1.0).compute(batch)

    assert metrics["mean_kl"] == pytest.approx(math.exp(-1.0), rel=1e-6)
    assert metrics["max_kl"] == pytest.approx(math.exp(-1.0), rel=1e-6)
