"""离线家族的两相位训练器 —— SFT 部分。

这一批要证明的三件事：

1. **骨架真的被共用了**：训练循环、checkpoint、resume、指纹全在 ``Trainer`` 里，
   ``OfflineTrainer`` 只写了「数据从哪来」与「前向算什么」。
   （``tests/test_trainer_boundary.py`` 用 AST 守着「没被复制第二份」。）
2. **条件依赖第二次成立**：SFT 的损失不 require ``ref_logprobs`` → Reference
   模型根本不会被构建，而 ``configs/model/`` 里那一段配置还原封不动地挂着。
3. **游标进 checkpoint**：resume 之后取到的数据不是从头开始的。
   不存游标的话，续跑会重训前面的样本 —— 而 loss 曲线看不出来。
"""

from __future__ import annotations

import pytest
import torch

from core import interfaces as F
from engine.build import build_trainer
from core.config import find_config, load_config
from engine.offline_trainer import OfflineTrainer
from engine.trainer import Trainer

CONFIGS = __import__("pathlib").Path(__file__).resolve().parent.parent / "configs"


def sft_config(**overrides):
    """``sft_config(**{"data.batch_size": 4})`` —— 点号路径覆写。

    路径段里全是数字的按**列表下标**解释（``algorithm.losses.0.weight``），
    否则 DictConfig 会把它当字符串键，报「ListConfig indices must be integers」。
    """
    cfg = load_config(find_config("sft", CONFIGS))
    for key, value in overrides.items():
        target = cfg
        parts = key.split(".")
        for part in parts[:-1]:
            target = target[int(part) if part.isdigit() else part]
        last = parts[-1]
        target[int(last) if last.isdigit() else last] = value
    return cfg


# =====================================================================
# 构造与分派
# =====================================================================
def test_build_trainer_dispatches_on_kind():
    trainer = build_trainer(sft_config())
    assert isinstance(trainer, OfflineTrainer)
    assert isinstance(trainer, Trainer)


def test_unknown_kind_is_rejected():
    cfg = sft_config()
    cfg.trainer.kind = "reinforcement"
    with pytest.raises(ValueError, match="未知的 trainer.kind"):
        build_trainer(cfg)


def test_rl_configs_still_dispatch_to_rl_trainer():
    """八个既有配置一个字都没改 —— 靠的就是 kind 缺省为 rl。"""
    from engine.rl_trainer import RLTrainer

    trainer = build_trainer(load_config(find_config("grpo", CONFIGS)))
    assert isinstance(trainer, RLTrainer)


# =====================================================================
# 核心主张：SFT 不建 Reference
# =====================================================================
def test_sft_builds_no_reference_and_no_critic():
    """base.yaml 里 critic / reference 两段配置还在，模型就是不会被加载。

    这是「配置里写了某一行 ≠ 那个模型会被加载」在第二个算法家族里的样子。
    一行 if-else 都不用写 —— 它是 ``cross_entropy`` 的 requires 推出来的。
    """
    trainer = build_trainer(sft_config())
    assert trainer.reference is None
    assert trainer.critic is None
    assert trainer.plan.need_reference is False
    assert trainer.plan.need_critic is False
    assert F.REF_LOGPROBS not in trainer.plan.needed


def test_sft_assembly_needs_no_reward_machinery():
    """离线家族不跑打分与优势两个相位 —— 它连 rewards 都拿不到。

    所以一个误写 ``requires: {rewards}`` 的离线损失项会在装配时报错，
    而不是训练跑到一半才炸。这一条是 ``phases=F.OFFLINE_PHASES`` 换来的。
    """
    trainer = build_trainer(sft_config())
    assert F.REWARDS not in trainer.plan.providers
    assert F.ADVANTAGES not in trainer.plan.providers


def test_dataset_is_wired_into_the_plan():
    """数据集以 extra_components 的身份参与装配，但不该是任何模型的理由。"""
    trainer = build_trainer(sft_config())
    dataset = trainer.dataset
    assert dataset.provides == F.DATASET_OUTPUT_FIELDS
    assert "dataset/fixture_jsonl_sft" in trainer.plan.providers[F.RESPONSE_MASK]


# =====================================================================
# 一步训练
# =====================================================================
def test_train_step_returns_finite_metrics():
    trainer = build_trainer(sft_config())
    metrics = trainer.train_step()
    assert metrics
    for key, value in metrics.items():
        assert value == value, f"{key} 是 NaN"


def test_train_step_crosses_exactly_one_global_step():
    """两个相位合成一个 ``global_step`` —— 相位不是步数。"""
    trainer = build_trainer(sft_config())
    trainer.train_step()
    trainer.train_step()
    assert trainer.global_step == 2


def test_loss_decreases_and_parameters_move():
    """SFT 在一个可拟合的玩具数据上应当真的在学。

    比对「前几步的均值」与「后几步的均值」而不是首尾两个点：单步的损失有采样
    噪声（每个 step 换一批数据），拿两个点比会把噪声当成信号。
    """
    trainer = build_trainer(sft_config())
    before = [p.detach().clone() for p in trainer.actor.parameters()]
    losses = [trainer.train_step()["train/loss"] for _ in range(30)]
    head = sum(losses[:5]) / 5
    tail = sum(losses[-5:]) / 5
    assert tail < head * 0.75, f"loss 没降：{head:.3f} -> {tail:.3f}"
    after = list(trainer.actor.parameters())
    assert any(not torch.equal(a, b) for a, b in zip(before, after))
    assert all(torch.isfinite(p).all() for p in after)


def test_perplexity_is_reported():
    """困惑度是唯一一个跨模型、跨数据都能看懂的量。"""
    trainer = build_trainer(sft_config())
    metrics = trainer.train_step()
    key = "loss/cross_entropy/perplexity"
    assert key in metrics
    assert metrics[key] > 1.0


def test_gradient_actually_flows_through_the_loss():
    """``train/grad_norm`` 非零 = 梯度真的从损失传回了 actor。"""
    trainer = build_trainer(sft_config())
    metrics = trainer.train_step()
    assert metrics["train/grad_norm"] > 0.0


def test_epochs_reuse_the_same_batch():
    """``algorithm.epochs`` 的语义是「**同一个 batch** 过几遍」。

    与 RL 侧完全一致（那里是「同一批 rollout 数据复用几遍」）。
    没有这条约束的话，同一个配置键在两个家族里含义不同 —— 而那是将来最容易
    出错的地方。
    """
    one = build_trainer(sft_config(**{"algorithm.epochs": 1}))
    two = build_trainer(sft_config(**{"algorithm.epochs": 2}))
    assert two.dataset.batch_size == one.dataset.batch_size
    metrics_one = one.train_step()
    metrics_two = two.train_step()
    # 同一个 batch 过两遍 -> loss 的取值不同，但两者都只推进了一步
    assert one.global_step == two.global_step == 1
    assert metrics_one["train/loss"] != pytest.approx(metrics_two["train/loss"])


# =====================================================================
# 数据游标
# =====================================================================
def test_cursor_advances_between_steps():
    trainer = build_trainer(sft_config())
    assert trainer._cursor == 0
    trainer.train_step()
    assert trainer._cursor == trainer.dataset.batch_size


def test_cursor_is_saved_in_the_checkpoint(tmp_path):
    """不存游标的话，resume 会从数据集开头重训 —— 从 loss 曲线上看不出来。"""
    trainer = build_trainer(sft_config(**{"checkpointer.save_dir": str(tmp_path)}))
    trainer.train_step()
    trainer.train_step()
    state = trainer.state_dict()
    # sampler_pos 是「一共消费了多少样本」，不是取模后的下标 ——
    # 刚好走完一圈时它也必须是 8 而不是 0（见 BaseDataset.next_batch_indices）。
    assert state.sampler_pos == trainer.dataset.batch_size * 2
    assert state.sampler_pos != 0

    path = trainer.save_checkpoint(str(tmp_path / "step_2"))
    fresh = build_trainer(sft_config(**{"checkpointer.save_dir": str(tmp_path)}))
    assert fresh._cursor == 0
    fresh.resume(path)
    assert fresh._cursor == trainer._cursor


def test_resume_continues_from_the_same_data(tmp_path):
    """续跑取到的数据必须与不中断时**完全一样**。"""
    cfg = sft_config(**{"checkpointer.save_dir": str(tmp_path)})
    trainer = build_trainer(cfg)
    trainer.train_step()
    path = trainer.save_checkpoint(str(tmp_path / "step_1"))
    expected_next, _ = trainer.dataset.next_batch_indices(trainer._cursor, trainer.dataset.batch_size)

    fresh = build_trainer(sft_config(**{"checkpointer.save_dir": str(tmp_path)}))
    fresh.resume(path)
    got_next, _ = fresh.dataset.next_batch_indices(fresh._cursor, fresh.dataset.batch_size)
    assert got_next == expected_next


def test_full_checkpoint_round_trip_reproduces_the_run(tmp_path):
    """存 → 读 → 续跑，之后每一步的指标都应当逐位重现。

    这条覆盖的是骨架里最容易出错的那部分：RNG 状态、优化器状态、调度器、
    以及数据游标。任何一样没恢复，指标都会分叉。
    """
    cfg = sft_config(**{"checkpointer.save_dir": str(tmp_path)})
    trainer = build_trainer(cfg)
    for _ in range(2):
        trainer.train_step()
    path = trainer.save_checkpoint(str(tmp_path / "step_2"))

    fresh = build_trainer(sft_config(**{"checkpointer.save_dir": str(tmp_path)}))
    fresh.resume(path)
    for _ in range(3):
        a = trainer.train_step()
        b = fresh.train_step()
        assert a["train/loss"] == pytest.approx(b["train/loss"], abs=1e-6)


# =====================================================================
# 配置指纹
# =====================================================================
def test_changing_the_dataset_changes_the_fingerprint():
    """换了数据集文件却续跑旧 checkpoint，游标会落在另一个数据集的位置上。

    ``data`` 必须在指纹里，否则这条会被静默放过。
    """
    a = build_trainer(sft_config())
    b = build_trainer(sft_config(**{"data.path": "memory://other"}))
    assert a._cfg_hash() != b._cfg_hash()


def test_changing_the_loss_changes_the_fingerprint():
    a = build_trainer(sft_config())
    b = build_trainer(sft_config(**{"algorithm.losses.0.reduction": "seq_mean"}))
    assert a._cfg_hash() != b._cfg_hash()


def test_resume_rejects_a_different_dataset(tmp_path):
    cfg = sft_config(**{"checkpointer.save_dir": str(tmp_path)})
    trainer = build_trainer(cfg)
    trainer.train_step()
    path = trainer.save_checkpoint(str(tmp_path / "step_1"))

    other = build_trainer(
        sft_config(**{"checkpointer.save_dir": str(tmp_path), "data.path": "memory://other"})
    )
    with pytest.raises(ValueError, match="配置指纹"):
        other.resume(path)


# =====================================================================
# 静态校验
# =====================================================================
def test_batch_size_larger_than_dataset_fails_at_startup():
    """启动即失败，而不是第一步才失败。"""
    with pytest.raises(ValueError, match="超过了数据集大小"):
        build_trainer(sft_config(**{"data.batch_size": 999}))


def test_zero_weight_loss_leaves_nothing_to_train():
    with pytest.raises(ValueError, match="没有任何权重非零的损失项"):
        build_trainer(sft_config(**{"algorithm.losses.0.weight": 0.0}))


def test_unknown_component_name_lists_candidates():
    from core.registry import get

    with pytest.raises(KeyError, match="已注册的 loss 组件"):
        get("loss", "cross_entropyy")


# =====================================================================
# DPO：同一个训练器，只换了一次切分策略
# =====================================================================
# DPO 的损失怎么算、Reference 怎么被推导出来，都在 tests/test_dpo.py 里。
# 这一段只盯**训练器自己**的行为：它怎么决定按行切还是按组切。
def dpo_config(**overrides):
    cfg = load_config(CONFIGS / "dpo.yaml")
    for key, value in overrides.items():
        target = cfg
        parts = key.split(".")
        for part in parts[:-1]:
            target = target[int(part) if part.isdigit() else part]
        last = parts[-1]
        target[int(last) if last.isdigit() else last] = value
    return cfg


def test_dpo_still_dispatches_to_the_offline_trainer():
    """DPO 是离线家族 —— 它没有 rollout、没有奖励，只是损失换了一个。"""
    trainer = build_trainer(dpo_config())
    assert isinstance(trainer, OfflineTrainer)


def test_split_strategy_follows_the_loss_declaration():
    """SFT 按行切，DPO 按组切 —— 判据是损失项的声明，不是配置开关。

    与 ``RewardProcessor.changes_batch_size`` 同一套做法：写这个损失的人知道
    它需要什么，配 YAML 的人不一定。
    """
    sft = build_trainer(sft_config())
    dpo = build_trainer(dpo_config())
    assert sft._needs_intact_groups() is False
    assert dpo._needs_intact_groups() is True


def test_group_wise_split_survives_a_real_pair_batch():
    """端到端地看一眼切出来的块：每一块里每一对都是完整的。

    这里没有检查「损失算得对不对」（那是 test_dpo.py 的事），只检查
    **切分没把一个对拆散** —— 拆散之后 DPO 会在 compute() 报错，但那是
    事后才发现；这条是事前的证据。
    """
    trainer = build_trainer(dpo_config())
    batch = trainer.dataset.build_batch([0, 1, 2, 3])
    assert len(batch) == 8

    chunks = trainer._split_for_train(batch, 4, seed=0)
    assert len(chunks) == 2
    for chunk in chunks:
        signs = chunk[F.PREFERENCE].reshape(-1, 2)
        assert torch.equal(signs.sum(dim=1), torch.zeros(signs.shape[0]))
        assert torch.equal(
            signs.abs().sum(dim=1), torch.full((signs.shape[0],), 2.0)
        )


def test_intact_groups_is_a_union_not_a_consensus():
    """一个需要整组的项 + 一个不需要的项 -> 仍然整组地切。

    取并集而不是「要求所有项都同意」：按组切对逐行的项完全无害（它本来就
    逐行独立），反过来则会算错。这条挡住的是「加了一个 cross_entropy 之后
    DPO 悄悄退化成按行切」这种改动 —— 它不会报错，只会让 loss 曲线变得很好看。
    """
    cfg = dpo_config()
    cfg.algorithm.losses.append(
        {"type": "cross_entropy", "weight": 0.5, "reduction": "token_mean"}
    )
    trainer = build_trainer(cfg)
    assert trainer._needs_intact_groups() is True
