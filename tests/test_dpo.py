"""DPO —— 隐式强化信号。

这一批要证明的四件事：

1. **Reference 是被推导出来的，不是被写出来的**。dpo.yaml 里没有 reference
   那一行，sft.yaml 里也没有 —— 差别只在损失项的 ``requires`` 里有没有
   ``ref_logprobs``。两条配置对同一个 ``base.yaml`` 得到不同的模型清单。
2. **损失靠 ``preference`` 而不是行序**。交换一个对内的两行，损失逐位不变。
   靠位置（「第 0 行是 chosen」）的实现在任何一次 split / filter 之后会静默训反。
3. **一个对必须整对地进同一个前向**。切散了要在 ``compute()`` 就报错，
   而不是算出一个看起来合理的错值。
4. **``masked_sum`` 而不是 ``masked_mean``**。Δ 是逐 token 累加。写成 mean
   会得到一个「形状对、数值差一个 token 数因子」的量 —— 它不会报错，
   只会训练另一个目标。
"""

from __future__ import annotations

import math
from pathlib import Path

import pytest
import torch

from core import interfaces as F
from core.batch import Batch
from components.losses.dpo import DPOLoss
from engine.build import build_trainer
from core.config import load_config

CONFIGS = Path(__file__).resolve().parent.parent / "configs"


def dpo_config(**overrides):
    """``dpo_config(**{"algorithm.mini_batch_size": 3})`` —— 点号路径覆写。"""
    cfg = load_config(CONFIGS / "dpo.yaml")
    for key, value in overrides.items():
        target = cfg
        parts = key.split(".")
        for part in parts[:-1]:
            target = target[int(part) if part.isdigit() else part]
        last = parts[-1]
        target[int(last) if last.isdigit() else last] = value
    return cfg


# ======================================================================
# 手工构造的批次 —— 单元测试直接盯着公式
# ======================================================================
def _as_tensor(value) -> torch.Tensor:
    """已经是张量就**原样返回** —— ``torch.tensor(张量)`` 会 detach 掉计算图，
    而那正好是「梯度有没有流回去」这一类测试要观察的东西。"""
    if isinstance(value, torch.Tensor):
        return value
    return torch.tensor(value, dtype=torch.float32)


def make_batch(curr, ref, signs, mask=None) -> Batch:
    """把逐行的 ``curr`` / ``ref`` / ``mask`` 装成一个成对 batch。

    每一行给一组 logprob；``signs`` 决定它在对它内的身份。
    """
    curr = _as_tensor(curr)
    rows = len(curr)
    mask = mask if mask is not None else [[1.0] * curr.shape[1]] * rows
    return Batch(
        tensors={
            F.CURR_LOGPROBS: curr,
            F.REF_LOGPROBS: _as_tensor(ref),
            F.RESPONSE_MASK: _as_tensor(mask),
            F.PREFERENCE: _as_tensor(signs),
            F.GROUP_IDS: torch.tensor([i // 2 for i in range(rows)], dtype=torch.long),
        },
        meta={F.NUM_GENERATIONS: 2},
    )


def one_pair(curr_w, ref_w, curr_l, ref_l, **kwargs) -> Batch:
    """一个偏好对的便捷构造：chosen 在前、rejected 在后。"""
    return make_batch([curr_w, curr_l], [ref_w, ref_l], [1.0, -1.0], **kwargs)


# ======================================================================
# 契约声明
# ======================================================================
def test_dpo_declares_its_dependencies():
    """requires 里写着 ref_logprobs —— 这一行就是 Reference 被构建的全部理由。"""
    assert DPOLoss.requires == frozenset({
        F.CURR_LOGPROBS, F.REF_LOGPROBS, F.RESPONSE_MASK, F.PREFERENCE,
    })
    assert DPOLoss().name() == "dpo"


def test_dpo_only_needs_curr_logprobs_differentiable():
    """ref_logprobs 是冻结副本产出的常数，不该被声明成可微的。

    声明错了会在装配时被冲突检查拦下 —— 但这里直接把正确值钉住。
    """
    assert DPOLoss.grad_fields == frozenset({F.CURR_LOGPROBS})


def test_dpo_requires_intact_pairs():
    """组件声明，不是配置开关：写这个损失的人知道它需要什么。"""
    assert DPOLoss.needs_intact_groups is True


def test_rejects_impossible_hyperparameters():
    with pytest.raises(ValueError, match="beta 必须 >= 0"):
        DPOLoss(beta=-0.1)
    # 0.5 意味着 chosen 与 rejected 完全对称 —— 损失恒为 log 2、梯度恒为 0
    with pytest.raises(ValueError, match="label_smoothing"):
        DPOLoss(label_smoothing=0.5)


# ======================================================================
# 公式
# ======================================================================
def test_loss_matches_the_closed_form():
    """``−log σ(β(Δ_w − Δ_l))``，其中 Δ 是**逐 token 累加**。

    row0 (chosen):   Σ(curr − ref) = (1+2+3) − (0+0+0) = 6
    row1 (rejected): Σ(curr − ref) = (0+0+0) − (1+1+1) = -3
    margin = 6 − (-3) = 9
    """
    loss_fn = DPOLoss(beta=0.1)
    batch = one_pair([1.0, 2.0, 3.0], [0.0, 0.0, 0.0],
                     [0.0, 0.0, 0.0], [1.0, 1.0, 1.0])
    value, metrics = loss_fn.compute(batch)

    expected = -math.log(1.0 / (1.0 + math.exp(-0.1 * 9.0)))
    assert float(value) == pytest.approx(expected, abs=1e-6)
    assert metrics["margin"] == pytest.approx(9.0, abs=1e-6)
    assert metrics["implicit_reward_gap"] == pytest.approx(0.9, abs=1e-6)
    assert metrics["accuracy"] == 1.0


def test_delta_is_a_sum_not_a_mean():
    """``masked_sum`` 而不是 ``masked_mean``：Δ 的分母是 1，不是 token 数。

    写成 mean 的话这里会得到 1.5 而不是 3，损失照样降、曲线照样好看 ——
    只是训练的是「平均对数比」这个另一个目标。这条断言把它钉住。
    """
    loss_fn = DPOLoss(beta=1.0)
    # chosen 行两个有效 token：(1-0) + (2-0) = 3；第三列被 mask 掉，不参与
    batch = one_pair([1.0, 2.0, 999.0], [0.0, 0.0, 999.0],
                     [0.0, 0.0, 0.0], [0.0, 0.0, 0.0],
                     mask=[[1.0, 1.0, 0.0], [1.0, 1.0, 0.0]])
    _, metrics = loss_fn.compute(batch)
    assert metrics["margin"] == pytest.approx(3.0, abs=1e-6)   # 不是 1.5


def test_masked_tokens_do_not_contribute():
    """mask 掉的位置即使差得离谱也不能影响 margin。"""
    loss_fn = DPOLoss(beta=1.0)
    a = one_pair([1.0, 0.0, 0.0], [0.0, 0.0, 0.0], [0.0] * 3, [0.0] * 3,
                 mask=[[1.0, 0.0, 0.0], [1.0, 0.0, 0.0]])
    b = one_pair([1.0, 500.0, -500.0], [0.0, 0.0, 0.0], [0.0] * 3, [0.0] * 3,
                 mask=[[1.0, 0.0, 0.0], [1.0, 0.0, 0.0]])
    _, ma = loss_fn.compute(a)
    _, mb = loss_fn.compute(b)
    assert ma["margin"] == pytest.approx(mb["margin"], abs=1e-6)


def test_the_loss_decreases_as_the_margin_grows():
    """模型的偏好越明确，损失越小 —— 单调性是这条损失最起码的合理性。"""
    loss_fn = DPOLoss(beta=0.1)
    values = []
    for gap in (0.0, 5.0, 20.0, 100.0):
        batch = one_pair([gap, 0.0, 0.0], [0.0] * 3, [0.0] * 3, [0.0] * 3)
        values.append(float(loss_fn.compute(batch)[0]))
    assert values == sorted(values, reverse=True)
    assert values[-1] < values[0]


def test_training_away_from_the_reference_is_penalised():
    """margin 为负（模型更偏好 rejected）时损失必须 > log 2。

    log 2 是「完全没有偏好」的基线 —— 超过它就说明模型正在被往反方向推。
    """
    loss_fn = DPOLoss(beta=0.1)
    batch = one_pair([0.0] * 3, [0.0] * 3, [3.0, 3.0, 3.0], [0.0] * 3)
    value, metrics = loss_fn.compute(batch)
    assert float(value) > math.log(2.0)
    assert metrics["accuracy"] == 0.0


# ======================================================================
# beta = 0 —— 退化成什么
# ======================================================================
def test_beta_zero_gives_log_two_and_no_gradient():
    """β=0 时 σ(0) 恒为 1/2，损失恒为 log 2，且**对 curr_logprobs 的梯度为 0**。

    这条不是在测一个边界值，而是在诚实地说明「调小 β」走到尽头是什么：
    目标函数里不再有偏好信号，只剩一个常数。
    """
    loss_fn = DPOLoss(beta=0.0)
    curr = torch.tensor([[1.0, 2.0, 3.0], [0.0, 0.0, 0.0]], requires_grad=True)
    ref = torch.zeros(2, 3)
    batch = make_batch(curr, ref, [1.0, -1.0])

    value, _ = loss_fn.compute(batch)
    assert float(value.detach()) == pytest.approx(math.log(2.0), abs=1e-6)

    value.backward()
    assert curr.grad is not None
    assert float(curr.grad.abs().sum()) == 0.0


def test_gradient_is_nonzero_when_beta_is_positive():
    """对照组：β>0 时梯度确实流回去。没有这一条，上面那条可能因别的原因通过。"""
    loss_fn = DPOLoss(beta=1.0)
    curr = torch.tensor([[1.0, 2.0, 3.0], [0.0, 0.0, 0.0]], requires_grad=True)
    ref = torch.zeros(2, 3)
    value, _ = loss_fn.compute(make_batch(curr, ref, [1.0, -1.0]))
    value.backward()
    assert float(curr.grad.abs().sum()) > 0.0


# ======================================================================
# 配对靠 preference，不靠行序
# ======================================================================
def test_swapping_the_two_rows_changes_nothing():
    """交换一个对内的两行，损失**逐位不变**。

    这条是「配对依据是 preference 字段而不是位置」的全部证据。靠位置的实现
    在这里会算出 ``Δ_l − Δ_w``，也就是**反过来的**梯度 —— 而它不报错，
    loss 照样降，只是模型在学「更喜欢差的那个」。
    """
    loss_fn = DPOLoss(beta=0.1)
    straight = one_pair([1.0, 2.0, 3.0], [0.0] * 3, [3.0, 0.0, 0.0], [1.0] * 3)
    swapped = make_batch(
        [[3.0, 0.0, 0.0], [1.0, 2.0, 3.0]],
        [[1.0] * 3, [0.0] * 3],
        [-1.0, 1.0],                       # 符号跟着行一起换
    )
    a, ma = loss_fn.compute(straight)
    b, mb = loss_fn.compute(swapped)
    assert float(a) == pytest.approx(float(b), abs=1e-6)
    assert ma["margin"] == pytest.approx(mb["margin"], abs=1e-6)


def test_flipping_the_signs_flips_the_margin():
    """把 chosen/rejected 标反 —— margin 变号，损失从 < log 2 变成 > log 2。

    这是上一条的对照：损失**确实**依赖符号，只是不依赖行的先后。
    没有这一条的话，「交换两行损失不变」也可能是实现把符号整个忽略了。
    """
    loss_fn = DPOLoss(beta=0.1)
    rows = [[1.0, 0.0, 0.0], [0.0, 0.0, 0.0]]
    zeros = [[0.0] * 3] * 2

    right, m_right = loss_fn.compute(make_batch(rows, zeros, [1.0, -1.0]))
    flipped, m_flipped = loss_fn.compute(make_batch(rows, zeros, [-1.0, 1.0]))

    assert m_right["margin"] == pytest.approx(1.0, abs=1e-6)
    assert m_flipped["margin"] == pytest.approx(-1.0, abs=1e-6)
    assert float(right.detach()) < math.log(2.0) < float(flipped.detach())
    assert m_right["accuracy"] == 1.0
    assert m_flipped["accuracy"] == 0.0


def test_a_split_pair_is_rejected_at_compute_time():
    """把一对切到两个 mini-batch 里 —— 必须在 ``compute()`` 就报错。

    这里用 ``select`` 手工取出「两个 chosen」（对 0 的第 0 行 + 对 1 的第 0 行）。
    按行 ``split`` 打乱之后，块的边界恰好可能凑出这种组合 —— 那时的损失是
    ``Δ_w − Δ_w = 0``，loss 恒为 log 2、梯度恒为 0，训练悄悄停摆。
    """
    batch = make_batch(
        [[1.0, 0.0], [0.0, 0.0], [2.0, 0.0], [0.0, 0.0]],
        [[0.0] * 2] * 4,
        [1.0, -1.0, 1.0, -1.0],
    )
    broken = batch.select([0, 2])          # 两个 chosen，凑不成一个对
    with pytest.raises(ValueError, match="恰好包含一个 chosen"):
        DPOLoss(beta=0.1).compute(broken)


def test_every_group_wise_chunk_is_computable():
    """按组切分之后，**每一块**都能算 —— 这才是 trainer 实际走的那条路。"""
    batch = make_batch(
        [[1.0, 0.0], [0.0, 0.0], [2.0, 0.0], [0.0, 0.0], [3.0, 0.0], [0.0, 0.0]],
        [[0.0] * 2] * 6,
        [1.0, -1.0] * 3,
    )
    loss_fn = DPOLoss(beta=0.1)
    chunks = batch.split_by_group(2, shuffle=True, seed=1)
    assert len(chunks) == 3
    for chunk in chunks:
        value, _ = loss_fn.compute(chunk)
        assert torch.isfinite(value)


def test_odd_sized_batch_is_rejected():
    """不成对的 batch 连 reshape 都过不去 —— 报错信息指向 split。"""
    batch = make_batch([[1.0, 0.0]] * 3, [[0.0] * 2] * 3, [1.0, -1.0, 1.0])
    with pytest.raises(ValueError, match="整除"):
        DPOLoss(beta=0.1).compute(batch)


# ======================================================================
# label_smoothing
# ======================================================================
def test_label_smoothing_puts_a_floor_under_the_loss():
    """ε>0 时损失有正的下界 ``H(ε)``（二元熵），且极小值落在**有限的** margin 上。

    这就是 DPO 里 label smoothing 的机制，值得写清楚：它把误差项加上了
    ``−ε·log σ(−β·margin)``，而这一项在 margin 很大时约等于 ``ε·β·margin`` ——
    **线性增长**。于是「把 chosen 和 rejected 的差距推到无穷」不再是免费的，
    最优的 margin 停在 ``log((1-ε)/ε)/β`` 处。硬标签（ε=0）没有这个约束，
    margin 可以一路涨下去，那正是过拟合的签名。

    注意损失不是「变小」而是「变大」—— 所以下一条断言是 ≥ 而不是 ≤。
    """
    eps, beta = 0.1, 0.1
    soft = DPOLoss(beta=beta, label_smoothing=eps)
    entropy = -(1 - eps) * math.log(1 - eps) - eps * math.log(eps)

    def loss_at(margin: float) -> float:
        batch = one_pair([margin, 0.0, 0.0], [0.0] * 3, [0.0] * 3, [0.0] * 3)
        return float(soft.compute(batch)[0])

    # 下界：无论 margin 多大，损失都不低于 H(ε)
    for margin in (0.0, 5.0, 22.0, 100.0, 1000.0):
        assert loss_at(margin) >= entropy - 1e-6

    # 极小值点在 σ(β·margin) = 1-ε 处，即 margin = log((1-ε)/ε)/β
    best = math.log((1 - eps) / eps) / beta
    assert loss_at(best) == pytest.approx(entropy, abs=1e-6)
    assert loss_at(best * 0.5) > loss_at(best)
    assert loss_at(best * 2.0) > loss_at(best)

    # 硬标签没有下界：margin 够大时损失可以任意接近 0
    hard = DPOLoss(beta=beta, label_smoothing=0.0)
    batch = one_pair([1000.0, 0.0, 0.0], [0.0] * 3, [0.0] * 3, [0.0] * 3)
    assert float(hard.compute(batch)[0]) < 1e-6


# ======================================================================
# 缺失字段
# ======================================================================
def test_missing_preference_is_reported_by_name():
    batch = one_pair([1.0, 0.0], [0.0] * 2, [0.0] * 2, [0.0] * 2)
    del batch.tensors[F.PREFERENCE]
    with pytest.raises(KeyError, match="preference"):
        DPOLoss(beta=0.1).compute(batch)


def test_missing_ref_logprobs_points_at_the_plan():
    """SFT 数据配 DPO 损失时，这条错误信息要把人引向 requires / plan_assembly。"""
    batch = one_pair([1.0, 0.0], [0.0] * 2, [0.0] * 2, [0.0] * 2)
    del batch.tensors[F.REF_LOGPROBS]
    with pytest.raises(KeyError, match="ref_logprobs"):
        DPOLoss(beta=0.1).compute(batch)


# ======================================================================
# 装配：Reference 是被推导出来的
# ======================================================================
def test_dpo_builds_a_reference_and_sft_does_not():
    """同一份 base.yaml，两条配置，两种模型清单。

    差别只有损失项的 ``requires`` 里有没有 ``ref_logprobs`` ——
    两个 YAML 里都没有 reference 那一行，它一直在 base.yaml 里挂着。
    """
    dpo = build_trainer(dpo_config())
    sft = build_trainer(load_config(CONFIGS / "sft.yaml"))

    assert dpo.plan.need_reference is True
    assert dpo.reference is not None
    assert dpo.plan.model_reasons[F.MODEL_REFERENCE] == ["loss/dpo"]

    assert sft.plan.need_reference is False
    assert sft.reference is None

    # 两者都不构建 Critic：离线家族没有优势，也就没有价值函数
    assert dpo.critic is None and sft.critic is None


def test_reference_is_reachable_from_the_dpo_loss():
    """名字对不上就白搭：损失项要的字段得真的被写进 Batch。"""
    trainer = build_trainer(dpo_config())
    assert F.REF_LOGPROBS in trainer.plan.needed
    assert F.PREFERENCE in trainer.plan.providers
    assert trainer.plan.providers[F.PREFERENCE] == ["dataset/preference"]


def test_sft_data_with_a_dpo_loss_is_rejected_at_assembly():
    """装配期就失败，而不是第一步训练时。

    这正是 ``PREFERENCE`` 没有被塞进 ``DATASET_OUTPUT_FIELDS`` 换来的：
    SFT 数据集的 provides 里没有它，于是「拿错数据配损失」在**装配**阶段
    就被指出来，错误信息说的是「没有人能提供 preference」。
    """
    with pytest.raises(ValueError, match="preference"):
        build_trainer(dpo_config(**{"data.type": "fixture_jsonl_sft"}))


def test_dpo_trains_without_a_reward_model():
    """没有 scorer、没有 processor、没有 advantage —— 一个字都没配。

    离线家族的 ``OFFLINE_PHASES`` 里根本没有打分与优势两个相位，
    所以它们从配置到装配都不存在。
    """
    trainer = build_trainer(dpo_config())
    assert F.REWARDS not in trainer.plan.providers
    assert F.ADVANTAGES not in trainer.plan.providers
    assert F.REWARDS not in trainer.plan.needed


# ======================================================================
# 训练：整条链
# ======================================================================
def test_mini_batch_size_must_be_a_multiple_of_the_group_size():
    """切出半个对 = 算不出损失。启动即失败，不是训练到一半才炸。"""
    with pytest.raises(ValueError, match="整数倍"):
        build_trainer(dpo_config(**{"algorithm.mini_batch_size": 3}))


def test_train_step_produces_finite_metrics():
    trainer = build_trainer(dpo_config())
    metrics = trainer.train_step()
    assert metrics
    for key, value in metrics.items():
        assert value == value, f"{key} 是 NaN"
    assert "loss/dpo" in metrics
    assert "loss/dpo/implicit_reward_gap" in metrics


def test_initial_loss_is_near_log_two():
    """训练开始前，模型对 chosen / rejected 没有系统性偏好时损失应接近 log 2。

    这是「损失尺度对不对」的 sanity check：如果第一次算出来是 5 或 0.01，
    多半是 Δ 少乘/多乘了一个 token 数。
    """
    trainer = build_trainer(dpo_config())
    metrics = trainer.train_step()
    assert 0.0 < metrics["loss/dpo"] <= math.log(2.0) + 0.5


def test_training_raises_the_implicit_reward_gap():
    """DPO 唯一能看出「在学」的量：β·margin 应当随训练上升。

    loss 下降本身说明不了什么 —— 恒为 log 2 的退化实现也有平坦的曲线。
    """
    trainer = build_trainer(dpo_config(**{"algorithm.epochs": 4}))
    gaps = [trainer.train_step()["loss/dpo/implicit_reward_gap"] for _ in range(12)]
    head = sum(gaps[:4]) / 4
    tail = sum(gaps[-4:]) / 4
    assert tail > head, f"隐式奖励差没有上升：{head:.4f} -> {tail:.4f}"


def test_gradient_flows_through_dpo():
    trainer = build_trainer(dpo_config())
    assert trainer.train_step()["train/grad_norm"] > 0.0


def test_reference_is_frozen():
    """π_ref 的参数不能在训练中被更新 —— 否则它就不再是「参考」。"""
    trainer = build_trainer(dpo_config())
    before = [p.detach().clone() for p in trainer.reference.parameters()]
    for _ in range(2):
        trainer.train_step()
    after = list(trainer.reference.parameters())
    assert all(torch.equal(a, b) for a, b in zip(before, after))


def test_actor_moves_away_from_the_reference():
    """训练确实改变了 π_θ —— 与上一条合起来才是「Δ 在动」的完整证据。"""
    trainer = build_trainer(dpo_config())
    before = [p.detach().clone() for p in trainer.actor.parameters()]
    trainer.train_step()
    after = list(trainer.actor.parameters())
    assert any(not torch.equal(a, b) for a, b in zip(before, after))


def test_epochs_reuse_the_same_batch():
    """``algorithm.epochs`` 在两个家族里都是「同一个 batch 过几遍」。"""
    one = build_trainer(dpo_config(**{"algorithm.epochs": 1}))
    two = build_trainer(dpo_config(**{"algorithm.epochs": 2}))
    m1 = one.train_step()
    m2 = two.train_step()
    assert one.global_step == two.global_step == 1
    assert m1["loss/dpo"] != pytest.approx(m2["loss/dpo"])


# ======================================================================
# checkpoint / 指纹
# ======================================================================
def test_cursor_advances_across_steps():
    """一个 train_step 消费 ``batch_size`` 个**对**（不是行）。"""
    trainer = build_trainer(dpo_config())
    assert trainer._cursor == 0
    trainer.train_step()
    assert trainer._cursor == trainer.dataset.batch_size


def test_changing_beta_changes_the_fingerprint():
    """β 改变的是目标函数，不是日志 —— 换它就得换指纹。"""
    a = build_trainer(dpo_config())
    b = build_trainer(dpo_config(**{"algorithm.losses.0.beta": 0.2}))
    assert a._cfg_hash() != b._cfg_hash()


def test_changing_the_preference_data_changes_the_fingerprint():
    a = build_trainer(dpo_config())
    b = build_trainer(dpo_config(**{"data.path": "memory://other"}))
    assert a._cfg_hash() != b._cfg_hash()


def test_checkpoint_round_trip_reproduces_the_run(tmp_path):
    """存 → 读 → 续跑，之后每一步的指标逐位重现。

    覆盖的是骨架里最容易出错的部分：RNG、优化器、调度器、数据游标。
    对 DPO 尤其要紧 —— 它还多一个 Reference 模型的状态。
    """
    cfg = dpo_config(**{"checkpointer.save_dir": str(tmp_path)})
    trainer = build_trainer(cfg)
    for _ in range(2):
        trainer.train_step()
    path = trainer.save_checkpoint(str(tmp_path / "step_2"))

    fresh = build_trainer(dpo_config(**{"checkpointer.save_dir": str(tmp_path)}))
    fresh.resume(path)
    for _ in range(3):
        a = trainer.train_step()
        b = fresh.train_step()
        assert a["loss/dpo"] == pytest.approx(b["loss/dpo"], abs=1e-6)
        assert a["loss/dpo/implicit_reward_gap"] == pytest.approx(
            b["loss/dpo/implicit_reward_gap"], abs=1e-6
        )


def test_chosen_equals_rejected_rows_are_dropped_and_reported(tmp_path):
    """Δ=0 的样本 loss 恒为 log 2、梯度是纯噪声 —— 丢掉并计数。

    它不会让训练差很多，但会让「loss 为什么降不下去」变成一个查不到的原因。
    """
    import json

    path = tmp_path / "pref.jsonl"
    rows = [
        {"prompt": "甲", "chosen": "一样", "rejected": "一样"},
        {"prompt": "乙", "chosen": "更好更长", "rejected": "更差"},
    ]
    with path.open("w", encoding="utf-8") as handle:
        for row in rows:
            handle.write(json.dumps(row, ensure_ascii=False) + "\n")

    from data.datasets import PreferenceDataset
    from tests.fixtures.tok import FakeTokenizer

    dataset = PreferenceDataset(source={"type": "file", "path": str(path)})
    dataset.bind_tokenizer(FakeTokenizer(vocab_size=64))
    assert len(dataset) == 1
    assert dataset.metrics()["data/dropped/chosen == rejected"] == 1.0
