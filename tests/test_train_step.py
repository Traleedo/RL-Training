"""端到端：真的构造 trainer、真的跑一个 train_step。

这一层验证的是「装配出来的东西能不能动」，用的是真模型 + 真自动微分
（见 ``tests/fixtures/tiny_lm.py``）。纯假模型能证明接口闭合，
但证明不了梯度语义 —— 而梯度悄悄为零恰恰是这类框架最危险的失效方式。

最有价值的断言是 ``train/ratio_first == 1``：第一个 mini-batch 里策略还没被
更新过，训练前向算出的 logprob 必须与 rollout 时刻的**完全一致**。
它一偏离，就说明 rollout 的 logprob 不是重新前向算的（或者算错了）。
"""

from __future__ import annotations

import math

import pytest
import torch
from omegaconf import OmegaConf

from core import interfaces as F
from core.batch import Batch
from engine.rl_trainer import RLTrainer

from tests.fixtures import make_config

PROMPTS = ["甲", "乙", "丙", "丁"]
MODES = ("grpo_like", "ppo_like")


def build_trainer(mode: str, **overrides) -> RLTrainer:
    return RLTrainer(make_config(mode, **overrides))


def build_emptying_trainer(controllers=None, mode: str = "grpo_like") -> RLTrainer:
    """把奖励处理链换成「全丢」的版本 —— 用来触发空批次守卫。

    processors / controllers 都是「列表里嵌字典」，用 ``make_config`` 的点号覆盖
    要拼字符串，容易在引号上翻车，所以直接 merge 结构。
    """
    cfg = make_config(mode)
    payload = {"reward": {"processors": [{"type": "fixture_drop_all"}]}}
    if controllers is not None:
        payload["algorithm"] = {"controllers": controllers}
    return RLTrainer(OmegaConf.merge(cfg, OmegaConf.create(payload)))


@pytest.fixture(scope="module")
def trained() -> dict[str, tuple[RLTrainer, dict[str, float]]]:
    """两种算法各跑一个 train_step，本模块内共享。

    共享是为了速度；代价是「每个 trainer 只能被 train_step 一次」这条隐含约束，
    所以需要多跑一步的测试自己新建 trainer（见文件末尾）。
    """
    out = {}
    for mode in MODES:
        trainer = build_trainer(mode)
        out[mode] = (trainer, trainer.train_step(PROMPTS))
    return out


@pytest.fixture
def grpo(trained):
    return trained["grpo_like"]


@pytest.fixture
def ppo(trained):
    return trained["ppo_like"]


# =====================================================================
# 装配结果
# =====================================================================
def test_grpo_builds_no_critic(grpo):
    trainer, _ = grpo
    assert trainer.critic is None
    assert trainer.reference is not None


def test_ppo_builds_critic_and_reference(ppo):
    trainer, _ = ppo
    assert trainer.critic is not None
    assert trainer.reference is not None


def test_rollout_and_actor_share_one_model_object(grpo):
    """单机研究原型下的核心决策：一个模型对象同时干 rollout 和训练。

    因此不存在权重同步，也不存在「两份权重不一致」这类问题。
    """
    trainer, _ = grpo
    assert trainer.rollout._model is trainer.actor.module


# =====================================================================
# 指标
# =====================================================================
@pytest.mark.parametrize("mode", MODES)
def test_all_metrics_are_finite(trained, mode):
    _, metrics = trained[mode]
    assert metrics, "train_step 没有返回任何指标"
    bad = {k: v for k, v in metrics.items() if not math.isfinite(v)}
    assert not bad, f"指标里有非有限值：{bad}"


@pytest.mark.parametrize("mode", MODES)
def test_ratio_first_is_exactly_one(trained, mode):
    """决策「rollout 后重新前向算 logprob」的判决性断言。

    如果这里用了 ``generate(output_scores=True)`` 的分数，这个值会明显偏离 1
    （生成时的 logits 与独立前向的 logits 在数值上不一致），
    PPO 的裁剪从第一个 mini-batch 起就是偏的。
    """
    _, metrics = trained[mode]
    assert metrics["train/ratio_first"] == pytest.approx(1.0, abs=1e-5)


@pytest.mark.parametrize("mode", MODES)
def test_raw_reward_stats_are_recorded_before_normalization(trained, mode):
    """归一化后的奖励均值恒为 0，只看它看不出「奖励在什么量级」。

    所以 trainer 在 processor 链之前额外记一份原始统计。
    """
    _, metrics = trained[mode]
    assert "reward/raw_mean" in metrics
    assert "reward/raw_std" in metrics
    assert math.isfinite(metrics["reward/raw_mean"])


@pytest.mark.parametrize("mode", MODES)
def test_grad_norm_is_recorded_and_finite(trained, mode):
    _, metrics = trained[mode]
    assert metrics["train/grad_norm"] >= 0.0
    assert math.isfinite(metrics["train/grad_norm"])


@pytest.mark.parametrize("mode", MODES)
def test_loss_terms_all_report_their_metrics(trained, mode):
    """每项损失都要留下 ``loss/{name}``，否则「哪一项在起作用」无从判断。"""
    _, metrics = trained[mode]
    reported = {k for k in metrics if k.startswith("loss/")}
    assert any("policy_gradient" in k for k in reported), reported


# =====================================================================
# 参数真的动了
# =====================================================================
@pytest.mark.parametrize("mode", MODES)
def test_parameters_actually_change(mode):
    """防止「训练跑完了但什么都没更新」这类假成功。"""
    trainer = build_trainer(mode)
    before = {n: p.detach().clone() for n, p in trainer.actor.named_parameters()}
    assert before, "actor 没有可训练参数"

    trainer.train_step(PROMPTS)

    changed = [
        n
        for n, p in trainer.actor.named_parameters()
        if not torch.equal(p.detach(), before[n])
    ]
    assert changed, "跑完一个 train_step 之后 actor 的参数一个都没变"


def test_critic_gets_its_own_learning_rate(ppo):
    """critic 用单独的 ``critic_lr``，且两者共用一个优化器（只需存一份状态）。"""
    trainer, _ = ppo
    lrs = [group["lr"] for group in trainer.optimizer.param_groups]
    assert len(lrs) == 2, "PPO 应当有 actor / critic 两个参数组"
    assert lrs[0] != lrs[1]


def test_critic_parameters_change_in_ppo():
    trainer = build_trainer("ppo_like")
    before = {n: p.detach().clone() for n, p in trainer.critic.named_parameters()}
    assert before

    trainer.train_step(PROMPTS)

    changed = [
        n
        for n, p in trainer.critic.named_parameters()
        if not torch.equal(p.detach(), before[n])
    ]
    assert changed, "value loss 声明了 grad_fields={values}，critic 却没学到东西"


# =====================================================================
# 显存相关：用后即弃的字段确实被丢了
# =====================================================================
def test_transient_fields_are_released(ppo):
    trainer, _ = ppo
    assert F.ROLLOUT_VALUES in trainer._releasable
    assert F.ROLLOUT_LOGPROBS not in trainer._releasable, (
        "PPO 的 loss term 还需要 rollout_logprobs，不该被释放"
    )


def test_grpo_never_needs_rollout_values(grpo):
    """GRPO 配置下没有任何组件需要 ``rollout_values`` —— 所以 Critic 不存在，
    释放清单里即便列着它也只是个空操作。"""
    trainer, _ = grpo
    assert F.ROLLOUT_VALUES not in trainer.plan.needed
    assert trainer.critic is None
    assert F.ROLLOUT_LOGPROBS not in trainer._releasable


# =====================================================================
# 多次 step
# =====================================================================
def test_multiple_steps_advance_global_step():
    """checkpoint 只落在 step 边界，所以 global_step 必须是可信的计数。"""
    trainer = build_trainer("grpo_like")
    assert trainer.global_step == 0

    trainer.train_step(PROMPTS)
    assert trainer.global_step == 1

    first = {n: p.detach().clone() for n, p in trainer.actor.named_parameters()}
    trainer.train_step([p + "二" for p in PROMPTS])
    assert trainer.global_step == 2
    assert any(
        not torch.equal(p.detach(), first[n]) for n, p in trainer.actor.named_parameters()
    )


# =====================================================================
# 空批次守卫
# =====================================================================
def test_the_nan_the_guard_avoids_is_real():
    """守卫存在的理由，做成可执行的事实。

    空批次**不会报错**：``split()`` 返回空列表 -> epoch 循环体一次都不执行 ->
    那道「总损失不携带梯度」的断言也在循环体内部、同样不触发；而
    ``_batch_metrics`` 会在 0 个元素上算出 NaN，``global_step`` 照常前进。

    如果哪天 ``_batch_metrics`` 改成能优雅处理空批次，这条会红 —— 那时可以
    重新判断守卫是否还有必要。在那之前它是「为什么必须有这个守卫」的证据。
    """
    trainer = build_trainer("grpo_like")
    empty = Batch(
        tensors={
            F.REWARDS: torch.zeros(0),
            F.RESPONSE_MASK: torch.zeros(0, 3),
            F.ADVANTAGES: torch.zeros(0, 3),
        }
    )
    assert len(empty) == 0

    reported = trainer._batch_metrics(empty)

    assert math.isnan(reported["rollout/reward_mean"]), (
        "空批次的奖励均值应当是 NaN —— 守卫之所以存在就是因为这个"
    )


def test_empty_batch_skips_the_step_instead_of_silently_advancing():
    """变红测试：奖励链丢空时，本步必须被显式跳过。

    没有守卫时的行为是「静默失效」：NaN 指标 + 零梯度 + global_step 虚增。
    所以这里断言的是三件事同时成立 —— 有跳过标记、没有 NaN、步数没动。
    """
    trainer = build_emptying_trainer()
    before = {n: p.detach().clone() for n, p in trainer.actor.named_parameters()}

    metrics = trainer.train_step(PROMPTS)

    assert metrics == {"train/skipped_step": 1.0}, (
        f"跳过的步应当只返回一个标记，实际返回：{metrics}"
    )
    assert trainer.global_step == 0, "跳过的步不能推进 global_step"
    assert all(math.isfinite(v) for v in metrics.values())
    assert "train/loss" not in metrics, "这一步根本没训练，不该有损失"
    assert all(
        torch.equal(p.detach(), before[n]) for n, p in trainer.actor.named_parameters()
    ), "跳过的步不该动任何参数"


def test_skipped_steps_do_not_accumulate_into_the_step_counter():
    """连续跳过多少次，global_step 都得停在原处 —— 它是 checkpoint 的唯一时间轴。"""
    trainer = build_emptying_trainer()

    for _ in range(3):
        trainer.train_step(PROMPTS)

    assert trainer.global_step == 0


def test_skipped_step_does_not_call_the_controller():
    """本步什么都没测到，让 β 基于一个缺省的 KL 去调整会更糟。

    这条同时钉住了守卫与钩子的**相对顺序**：``AdaptiveKLController`` 在没有
    ``loss/<term>/mean_kl`` 时会直接抛 KeyError，所以只要守卫跑在钩子之后，
    这个测试就会以异常失败，而不是断言失败。
    """
    controllers = [
        {"type": "adaptive_kl", "term": "fixture_kl", "target_kl": 0.01, "step_size": 0.5}
    ]
    trainer = build_emptying_trainer(controllers=controllers)
    kl = next(t for t, _ in trainer.loss_terms if t.name() == "fixture_kl")
    before = kl.coef

    metrics = trainer.train_step(PROMPTS)

    assert not any(k.startswith("controller/") for k in metrics), (
        f"跳过的步不该报告控制器状态：{metrics}"
    )
    assert kl.coef == before, "跳过的步不该调整 β"
