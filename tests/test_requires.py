"""依赖推导测试 —— 这是「换算法 = 改 YAML」这条主张的判决性证据。

如果 ``plan_assembly`` 没有真的在推导模型清单，而是永远把 actor / critic /
reference 三个都建出来，那么这个框架相对「一个算法一个脚本」没有任何优势。
所以这里必须断言 GRPO 配置下 ``need_critic is False``。
"""

from __future__ import annotations

import pytest

from core import interfaces as F
from core.base_loss import LossTerm
from core.component import Component
from core.registry import build
from engine.assembly import plan_assembly

from tests.fixtures import make_config


def plan_for(mode: str, **overrides):
    """照 trainer 的顺序构建逻辑组件并求装配计划（与 rl_trainer 阶段 1-2 一致）。"""
    cfg = make_config(mode, **overrides)
    processors = [build("processor", n) for n in cfg.reward.get("processors", []) or []]
    advantage = build("advantage", cfg.algorithm.advantage)

    terms = []
    for node in cfg.algorithm.losses:
        weight = float(node.get("weight", 1.0))
        if weight == 0.0:            # 零权重在求并集之前就被剔除
            continue
        terms.append((build("loss", node), weight))

    return cfg, plan_assembly(
        processors=processors, advantage=advantage, loss_terms=terms
    )


# =====================================================================
# 核心主张：算法差异 -> 模型清单差异
# =====================================================================
def test_grpo_like_needs_no_critic():
    """GRPO 一类的算法没有价值网络。配置里留着 critic 那一行也不该建它。"""
    _, plan = plan_for("grpo_like")
    assert plan.need_critic is False
    assert plan.need_reference is True       # kl 项需要 ref_logprobs
    assert plan.ok, plan.conflicts


def test_ppo_like_needs_both():
    _, plan = plan_for("ppo_like")
    assert plan.need_critic is True          # GAE 需要 rollout_values
    assert plan.need_reference is True
    assert plan.ok, plan.conflicts


def test_model_reasons_name_the_responsible_components():
    """可观测性：要说清「是哪个组件把 Critic 拉起来的」。

    奖励处理阶段的一个 processor 拉起一个几十亿参数的模型是反直觉的，
    启动日志里必须看得到原因。
    """
    _, plan = plan_for("ppo_like")
    assert any("gae" in reason for reason in plan.model_reasons["critic"])
    assert any("kl" in reason for reason in plan.model_reasons["reference"])


def test_train_phase_fields_are_not_treated_as_models():
    """curr_logprobs / values 由 actor / critic 在训练相位产生，
    不该被解读成「需要某个叫 curr_logprobs 的模型」。"""
    _, plan = plan_for("ppo_like")
    assert F.CURR_LOGPROBS in plan.needed
    assert set(plan.model_reasons) <= {"actor", "critic", "reference"}


# =====================================================================
# 零权重与条件依赖：两道「别白建模型」的闸门
# =====================================================================
def test_zero_weight_loss_does_not_pull_in_reference():
    """YAML 里留一行 ``weight: 0.0`` 不该白白把 Reference 拉起来。

    实现上要求剔除动作发生在求并集**之前** —— 这正是 plan_for 里那段
    skip 的用意，也是 trainer 阶段 1 的要求。
    """
    cfg = make_config("grpo_like")
    cfg.algorithm.losses = make_config("grpo_like").algorithm.losses
    # 把 kl 项权重置零
    for node in cfg.algorithm.losses:
        if node.type == "fixture_kl":
            node.weight = 0.0

    processors = [build("processor", n) for n in cfg.reward.processors]
    advantage = build("advantage", cfg.algorithm.advantage)
    terms = [
        (build("loss", node), float(node.get("weight", 1.0)))
        for node in cfg.algorithm.losses
        if float(node.get("weight", 1.0)) != 0.0
    ]
    plan = plan_assembly(processors=processors, advantage=advantage, loss_terms=terms)

    assert plan.need_reference is False


def test_coef_zero_releases_ref_logprobs_dependency():
    """条件依赖：coef == 0 的 KL 项在 __init__ 里退掉对 ref_logprobs 的依赖。

    类属性 ``requires`` 表达不了这件事（它看不到配置），所以 ``needed``
    必须是实例属性。
    """
    cfg, plan = plan_for("grpo_like")
    kl = build("loss", {"type": "fixture_kl", "coef": 1.0})
    assert F.REF_LOGPROBS in kl.needed

    free_kl = build("loss", {"type": "fixture_kl", "coef": 0.0})
    assert F.REF_LOGPROBS not in free_kl.needed

    # 换成免费的 KL 之后，Reference 就没人需要了
    others = [t for t in _terms_of(cfg) if t[0].name() != "fixture_kl"]
    plan = plan_assembly(
        processors=[build("processor", n) for n in cfg.reward.processors],
        advantage=build("advantage", cfg.algorithm.advantage),
        loss_terms=[*others, (free_kl, 0.1)],
    )
    assert plan.need_reference is False


def _terms_of(cfg):
    return [
        (build("loss", node), float(node.get("weight", 1.0)))
        for node in cfg.algorithm.losses
        if float(node.get("weight", 1.0)) != 0.0
    ]


# =====================================================================
# 启动即失败：未知字段与配置冲突
# =====================================================================
class _TypoLoss(Component):
    """故意把 rewards 拼成 reward —— 模仿最常见的一类手滑。"""

    category = "loss"
    requires = frozenset({"reward"})
    provides = frozenset()
    grad_fields = frozenset({F.CURR_LOGPROBS})


class _BadGradFieldLoss(Component):
    """把永远 detached 的 rollout_logprobs 声明成可微的。

    这会让策略梯度项恒为 0，而 loss 曲线看起来完全正常 —— 必须静态拦住。
    """

    category = "loss"
    requires = frozenset({F.ROLLOUT_LOGPROBS, F.RESPONSE_MASK})
    provides = frozenset()
    grad_fields = frozenset({F.ROLLOUT_LOGPROBS})


class _NormalizingAdvantage(Component):
    """自称「假定奖励已归一化」的 advantage，与归一化 processor 冲突。"""

    category = "advantage"
    requires = frozenset({F.REWARDS, F.RESPONSE_MASK})
    provides = frozenset({F.ADVANTAGES})
    assumes_normalized_rewards = True


def _plan_with(advantage, loss_terms=(), processors=()):
    return plan_assembly(
        processors=list(processors), advantage=advantage, loss_terms=list(loss_terms)
    )


def test_unknown_field_is_caught_at_startup():
    plan = _plan_with(_NormalizingAdvantage(), [(_TypoLoss(), 1.0)])
    assert "reward" in plan.unknown
    with pytest.raises(ValueError, match="拼错"):
        plan.raise_if_invalid()


def test_grad_field_outside_train_phase_is_a_conflict():
    plan = _plan_with(_NormalizingAdvantage(), [(_BadGradFieldLoss(), 1.0)])
    assert plan.conflicts
    assert any("grad_fields" in item for item in plan.conflicts)
    with pytest.raises(ValueError, match="静默失效"):
        plan.raise_if_invalid()


def test_double_normalization_is_a_conflict():
    """归一化做两次会把优势压成噪声级，而 loss 曲线看起来完全正常。

    所以 GRPO 的组内归一化归属唯一归 processor，advantage 只能自报
    是否假定奖励已归一化。
    """
    cfg = make_config("grpo_like")
    processors = [build("processor", n) for n in cfg.reward.processors]

    plan = _plan_with(_NormalizingAdvantage(), processors=processors)
    assert any("归一化冲突" in item for item in plan.conflicts)

    with pytest.raises(ValueError, match="归一化冲突"):
        plan.raise_if_invalid()


def test_no_conflict_when_only_one_side_normalizes():
    """fixture_broadcast 没有 assumes_normalized_rewards，所以不冲突。"""
    cfg = make_config("grpo_like")
    processors = [build("processor", n) for n in cfg.reward.processors]
    plan = _plan_with(build("advantage", cfg.algorithm.advantage), processors=processors)
    assert plan.conflicts == []


def test_describe_lists_models_and_reasons():
    _, plan = plan_for("grpo_like")
    text = plan.describe()
    assert "actor" in text
    assert "Critic 不会构建" in text


# =====================================================================
# 相位推导：家族能拿到哪些字段是**推出来的**，不是断言的
# =====================================================================
class _NeedsRewards(LossTerm):
    """一个偷偷依赖奖励的损失项 —— 离线家族不该接得住它。"""

    requires = frozenset({F.CURR_LOGPROBS, F.RESPONSE_MASK, F.REWARDS})

    def compute(self, batch):
        raise AssertionError("不该被调用")

    def name(self) -> str:
        return "needs_rewards"


def test_rl_phases_promise_the_rollout_fields():
    _, plan = plan_for("grpo_like")
    for field_name in (F.INPUT_IDS, F.RESPONSE_MASK, F.REWARDS, F.ADVANTAGES):
        assert field_name in plan.providers


def test_offline_phases_do_not_promise_rewards():
    """离线家族不跑打分与优势两个相位，所以它**没有** rewards。

    一张写死的「框架提供哪些字段」大表会让这句话变成「有」——
    于是 ``requires: {rewards}`` 的离线损失项通过装配检查，跑到一半才炸。
    """
    plan = plan_assembly(
        loss_terms=[(_NeedsRewards(), 1.0)], phases=F.OFFLINE_PHASES
    )
    assert F.REWARDS in plan.unknown
    with pytest.raises(ValueError, match="没有任何东西能提供"):
        plan.raise_if_invalid()


def test_offline_phases_still_promise_reference():
    """Reference 不在某个相位里 —— 它由 loss 的 requires 推导。

    SFT 的损失不 require(ref_logprobs) -> 不建；DPO require 了 -> 建。
    这就是「条件依赖」第二次成立的地方。
    """
    plan = plan_assembly(loss_terms=[(_NeedsRewards(), 1.0)], phases=F.OFFLINE_PHASES)
    assert plan.need_reference is False
    assert plan.need_critic is False       # rollout_values 也不该被许诺


def test_advantage_may_be_absent():
    """离线家族没有 advantage —— 传 None 而不是传一个空壳。

    空壳会带着它自己的 requires 混进并集，那比缺席更危险。
    """
    plan = plan_assembly(
        processors=(), advantage=None, loss_terms=[], phases=F.OFFLINE_PHASES
    )
    assert plan.ok
    assert plan.need_critic is False


def test_unknown_phase_name_is_rejected():
    """拼错相位名会让一个家族**少**拿到一批字段，症状很难联想到拼写。"""
    with pytest.raises(ValueError, match="未知的相位名"):
        plan_assembly(loss_terms=[], phases={"rollout", "rolloutt"})
