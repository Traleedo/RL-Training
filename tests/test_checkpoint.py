"""断点续训：存-读-续跑必须一致。

这里的重点不是「文件能不能写出来」，而是三件容易漏的事：

1. **状态真的被恢复了** —— 参数、global_step、优化器状态、RNG。
   少了 RNG，「续跑」出来的采样序列与不中断时不同，实验就不可复现了。
2. **配置指纹校验** —— 从 grpo 换到 ppo 却加载旧存档，权重与配置对不上，
   会以极难排查的方式失效。必须在加载时直接报错。
3. **只能在 step 边界存** —— ``train_step`` 内部是半完成状态。
"""

from __future__ import annotations

import torch

import pytest

from core.base_checkpoint import TrainerState
from engine.rl_trainer import RLTrainer

from tests.fixtures import make_config

PROMPTS = ["甲", "乙", "丙", "丁"]


def build_trainer(mode: str, save_dir: str | None = None, **overrides) -> RLTrainer:
    cfg = make_config(mode, **overrides)
    if save_dir is not None:
        cfg.checkpointer.save_dir = str(save_dir)
    return RLTrainer(cfg)


def snapshot(trainer: RLTrainer) -> dict[str, torch.Tensor]:
    return {n: p.detach().clone() for n, p in trainer.actor.named_parameters()}


def assert_same_params(trainer: RLTrainer, expected: dict[str, torch.Tensor]) -> None:
    actual = dict(trainer.actor.named_parameters())
    assert set(actual) == set(expected)
    for name, value in expected.items():
        assert torch.equal(actual[name].detach(), value), f"参数 {name} 没被恢复"


# =====================================================================
# 往返
# =====================================================================
def test_checkpoint_roundtrip(tmp_path):
    first = build_trainer("grpo_like", save_dir=tmp_path)
    first.train_step(PROMPTS)
    expected = snapshot(first)
    path = first.save_checkpoint()

    second = build_trainer("grpo_like", save_dir=tmp_path)
    # 先把它训到与存档不同的状态，否则「恢复成功」与「本来就一样」无法区分
    second.train_step(PROMPTS)
    second.train_step([p + "二" for p in PROMPTS])
    assert second.global_step == 2

    second.resume(path)

    assert_same_params(second, expected)
    assert second.global_step == first.global_step == 1


def _optimizer_moments(trainer: RLTrainer) -> dict[int, dict]:
    """把优化器状态里的张量拷出来，方便逐元素比对。"""
    state = trainer.optimizer.state_dict()["state"]
    return {
        param_id: {
            k: (v.detach().clone() if torch.is_tensor(v) else v)
            for k, v in entry.items()
        }
        for param_id, entry in state.items()
    }


def test_resume_restores_optimizer_state(tmp_path):
    """AdamW 的二阶矩丢了，续跑的头几步会与不中断时明显不同。"""
    first = build_trainer("ppo_like", save_dir=tmp_path)
    first.train_step(PROMPTS)
    expected = _optimizer_moments(first)
    assert expected, "训练一步之后优化器状态不应该是空的"
    path = first.save_checkpoint()

    second = build_trainer("ppo_like", save_dir=tmp_path)
    assert _optimizer_moments(second) == {}, "新 trainer 的优化器状态应当是空的"

    second.resume(path)

    restored = _optimizer_moments(second)
    assert set(restored) == set(expected)
    for param_id, entry in expected.items():
        for key, value in entry.items():
            actual = restored[param_id][key]
            if torch.is_tensor(value):
                assert torch.equal(actual, value), f"优化器状态 {key} 没被恢复"
            else:
                assert actual == value, f"优化器状态 {key} 没被恢复"


def test_rng_state_is_captured_for_all_sources(tmp_path):
    """RNG 是「可复现」这件事的全部依据，四路都要在。"""
    trainer = build_trainer("grpo_like", save_dir=tmp_path)
    trainer.train_step(PROMPTS)

    for key in ("python", "numpy", "torch"):
        assert key in trainer.state_dict().rng, f"RNG 状态里缺少 {key}"


def test_resume_restores_rng_state(tmp_path):
    """恢复之后随机数状态要回到存档那一刻，而不是停在新进程的初始状态。"""
    trainer = build_trainer("grpo_like", save_dir=tmp_path)
    trainer.train_step(PROMPTS)
    path = trainer.save_checkpoint()

    # 以文件里的存档为准 —— trainer.state_dict() 与 save_checkpoint() 之间
    # 随机数状态可能已经前进过，比对错了对象就会得到假失败。
    saved = trainer.checkpointer.load(path)

    torch.manual_seed(12345)                       # 先把随机数状态搅乱
    fresh = build_trainer("grpo_like", save_dir=tmp_path)
    fresh.resume(path)

    assert torch.equal(torch.get_rng_state(), saved.rng["torch"])


def test_auto_save_every_n_steps(tmp_path):
    """``every_n_steps`` 由 checkpointer 自己持有 —— 它是 checkpointer 的参数，
    不是 trainer 的，所以直接写在 YAML 的 checkpointer 节点下。"""
    trainer = build_trainer(
        "grpo_like", save_dir=tmp_path, **{"checkpointer.every_n_steps": 1}
    )
    assert trainer.checkpointer.every_n_steps == 1

    trainer.train_step(PROMPTS)
    latest = trainer.checkpointer.latest(str(tmp_path))
    assert latest is not None
    assert latest.endswith("step_00000001")


def test_no_auto_save_when_every_n_steps_is_zero(tmp_path):
    """0 表示只在手动调用时存 —— 研究原型下没人想每步都写盘。"""
    trainer = build_trainer("grpo_like", save_dir=tmp_path)
    trainer.train_step(PROMPTS)
    assert trainer.checkpointer.latest(str(tmp_path)) is None


# =====================================================================
# 配置指纹
# =====================================================================
def test_cfg_hash_differs_between_algorithms():
    """指纹覆盖 algorithm / reward / model 三块。"""
    assert build_trainer("grpo_like")._cfg_hash() != build_trainer("ppo_like")._cfg_hash()


def test_cfg_hash_ignores_run_name():
    """无关的改动（实验名、设备）不该让 resume 无谓失败。"""
    a = build_trainer("grpo_like")
    b = build_trainer("grpo_like", **{"trainer.run_name": "another-name"})
    assert a._cfg_hash() == b._cfg_hash()


def test_resume_rejects_mismatched_config(tmp_path):
    """从 grpo 换到 ppo 却加载旧存档 —— 必须直接报错而不是「看起来能跑」。"""
    grpo = build_trainer("grpo_like", save_dir=tmp_path)
    grpo.train_step(PROMPTS)
    path = grpo.save_checkpoint()

    ppo = build_trainer("ppo_like", save_dir=tmp_path)
    with pytest.raises(ValueError, match="配置指纹"):
        ppo.resume(path)


# =====================================================================
# 后端行为
# =====================================================================
def test_load_missing_file_reports_path(tmp_path):
    trainer = build_trainer("grpo_like", save_dir=tmp_path)
    with pytest.raises(FileNotFoundError, match="checkpoint 不存在"):
        trainer.resume(str(tmp_path / "step_00000099"))


def test_latest_returns_none_for_empty_dir(tmp_path):
    trainer = build_trainer("grpo_like", save_dir=tmp_path)
    assert trainer.checkpointer.latest(str(tmp_path / "nope")) is None


def test_keep_last_prunes_old_checkpoints(tmp_path):
    trainer = build_trainer(
        "grpo_like", save_dir=tmp_path, **{"checkpointer.keep_last": 2}
    )
    for _ in range(4):
        trainer.train_step(PROMPTS)
        trainer.save_checkpoint()

    kept = sorted(p.name for p in tmp_path.iterdir())
    assert kept == ["step_00000003", "step_00000004"]


def test_state_dict_is_a_trainer_state(tmp_path):
    trainer = build_trainer("grpo_like", save_dir=tmp_path)
    state = trainer.state_dict()
    assert isinstance(state, TrainerState)
    assert state.cfg_hash
    assert state.actor


def test_rng_capture_restore_is_symmetric():
    """直接对 TrainerState 的两个静态方法做一次往返 —— 与具体 trainer 无关。"""
    torch.manual_seed(0)
    state = TrainerState.capture_rng()
    expected = state["torch"].clone()

    torch.manual_seed(999)
    TrainerState.restore_rng(state)

    assert torch.equal(torch.get_rng_state(), expected)
