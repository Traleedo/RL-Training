"""控制器（有状态的系数调度器）的行为与绑定校验。

这个文件守着三个**不报错**的失败模式：

1. **空转的绑定** —— 控制器绑到一个不存在的项名，或绑到一个 ``coef == 0`` 的项。
   后者尤其隐蔽：``coef == 0`` 会让 Reference 模型根本不被构建，
   而控制器要把系数调上去之后读 ``ref_logprobs`` 时才会 KeyError ——
   错误发生在**第二步**，信息完全指不到配置上。
   所以它在装配阶段就必须被拦下来（下面有两条变红测试）。

2. **β 的静默丢失** —— resume 之后弹回 YAML 初值。惩罚强度不连续，
   续跑与不中断的训练不等价，而两条曲线看起来都很正常。

3. **控制器成为模型被构建的原因** —— 它的 ``requires`` 是空的，如果哪天有人
   「为了自洽」给它加上 ``ref_logprobs``，它就会成为 Reference 被拉起来的原因，
   而它根本没碰过那个字段。启动日志会把排查引向错误的方向。

方向测试刻意用「不可能达到的 target」而不是 fixture 的真实 KL 值 —— 测的是
更新规则的**符号**本身，与数据无关，所以不会被 fixture 的具体数值搞成脆弱测试。
"""

from __future__ import annotations

import math

import pytest
from omegaconf import OmegaConf

from core.base_loss import LossTerm
from core.registry import build
from engine.assembly import plan_assembly
from engine.rl_trainer import RLTrainer

from components.controllers import AdaptiveKLController, FixedKLController
from tests.fixtures import make_config

PROMPTS = ["甲", "乙", "丙", "丁"]


# =====================================================================
# 静态检查用的桩件 —— 刻意**不注册**
# =====================================================================
class _ProbeKL(LossTerm):
    """只为装配检查服务的最小损失项：有 ``coef``、名字可配。

    刻意不注册到注册表。``tests/test_grad_flow.py`` 会对**每个注册的** loss term
    做一次真 backward，一个 ``compute`` 会抛错的桩进去就是污染。
    """

    def __init__(self, coef: float = 0.01, name: str = "kl_probe") -> None:
        super().__init__()
        self.coef = float(coef)
        self._name = name

    def name(self) -> str:
        return self._name

    def compute(self, batch):  # pragma: no cover - 装配检查不会调用它
        raise AssertionError("静态检查不该调用 compute")


class _NoCoefTerm(LossTerm):
    """没有任何可调系数 —— 控制器无处写入。"""

    def __init__(self, name: str = "no_coef") -> None:
        super().__init__()
        self._name = name

    def name(self) -> str:
        return self._name

    def compute(self, batch):  # pragma: no cover
        raise AssertionError("静态检查不该调用 compute")


def plan_with(controllers, losses, *, advantage: str = "fixture_broadcast"):
    """照 trainer 的方式求装配计划（含 extra_components）。"""
    return plan_assembly(
        processors=[],
        advantage=build("advantage", {"type": advantage}),
        loss_terms=losses,
        extra_components=controllers,
    )


def conflicts_of(plan) -> str:
    return " | ".join(plan.conflicts)


def build_trainer(controllers, *, mode: str = "grpo_like", save_dir=None, **overrides):
    """构造带控制器的 trainer。

    ``controllers`` 直接写 Python 结构，不走 ``make_config`` 的点号覆盖 ——
    「列表里嵌字典」用 dotlist 表达要拼字符串，容易在引号上翻车。
    """
    cfg = make_config(mode, **overrides)
    cfg = OmegaConf.merge(cfg, OmegaConf.create({"algorithm": {"controllers": controllers}}))
    if save_dir is not None:
        cfg.checkpointer.save_dir = str(save_dir)
    return RLTrainer(cfg)


def kl_term(trainer: RLTrainer) -> LossTerm:
    """取 trainer 里那个被控制器盯着的损失项（fixture_kl）。"""
    for term, _ in trainer.loss_terms:
        if term.name() == "fixture_kl":
            return term
    raise AssertionError("配置里应当有 fixture_kl")


# =====================================================================
# 绑定：装配阶段就要拦下来
# =====================================================================
def test_binding_to_a_kl_term_is_accepted():
    term = _ProbeKL(coef=0.01, name="kl_probe")
    plan = plan_with([AdaptiveKLController(term="kl_probe")], [(term, 1.0)])
    assert plan.ok, conflicts_of(plan)


def test_zero_coef_target_is_rejected_because_reference_would_never_be_built():
    """变红测试：``coef == 0`` + 自适应控制器 = 第二步必炸的配置。

    ``coef == 0`` 时损失项会 release 掉 ``ref_logprobs``，于是 Reference 根本
    不被构建；控制器随后把系数调上去，读 ``ref_logprobs`` 时 KeyError。
    这个配置在启动时是**完全合法**的，只有跑到第二步才炸 —— 所以必须在装配
    阶段拦下来，而且报错要说清因果链。
    """
    plan = plan_with([AdaptiveKLController(term="kl_probe")], [(_ProbeKL(coef=0.0), 1.0)])

    assert not plan.ok, "coef=0 的目标项必须被拒绝"
    message = conflicts_of(plan)
    assert "Reference" in message, f"报错要说清 Reference 不会被构建：{message}"
    assert "coef" in message
    # 而且真的会抛 —— plan.ok 为 False 只是数据，raise_if_invalid 才是执行点
    with pytest.raises(ValueError, match="控制器"):
        plan.raise_if_invalid()


def test_unknown_term_name_lists_the_available_names():
    plan = plan_with(
        [AdaptiveKLController(term="kl_k3")], [(_ProbeKL(name="kl_probe"), 1.0)]
    )
    assert not plan.ok
    message = conflicts_of(plan)
    assert "kl_probe" in message, "报错要列出可用的项名"
    assert "name()" in message, "要提醒填的是 name() 而不是 YAML 的 type"
    assert "weight" in message, "要提醒零权重项在装配前就被剔除了"


def test_auto_detection_finds_the_only_kl_term():
    term = _ProbeKL(name="kl_probe")
    controller = AdaptiveKLController()  # 不写 term
    plan = plan_with([controller], [(term, 1.0)])
    assert plan.ok, conflicts_of(plan)

    controller.bind({"kl_probe": term})
    assert controller.target is term
    assert controller.target_name == "kl_probe"


def test_ambiguous_auto_detection_is_refused_rather_than_guessed():
    """两个 KL 估计量都在时，猜错不会有任何报错 —— 只会调错系数。"""
    term = _ProbeKL(name="kl_k1")
    plan = plan_with(
        [AdaptiveKLController()], [(term, 1.0), (_ProbeKL(name="kl_k3"), 1.0)]
    )
    assert not plan.ok
    assert "多个候选" in conflicts_of(plan)


def test_auto_detection_without_candidates_is_refused():
    plan = plan_with([AdaptiveKLController()], [(_ProbeKL(name="custom"), 1.0)])
    assert not plan.ok
    assert "探测不到" in conflicts_of(plan)


def test_two_controllers_on_the_same_term_are_rejected():
    """两个写入者 = 后写的赢，而谁后写取决于 YAML 顺序。"""
    plan = plan_with(
        [AdaptiveKLController(term="kl_probe"), FixedKLController(term="kl_probe")],
        [(_ProbeKL(name="kl_probe"), 1.0)],
    )
    assert not plan.ok
    assert "互相覆盖" in conflicts_of(plan)


def test_target_without_a_writable_coef_is_rejected():
    plan = plan_with([AdaptiveKLController(term="no_coef")], [(_NoCoefTerm(), 1.0)])
    assert not plan.ok
    assert "coef" in conflicts_of(plan)


def test_bind_is_a_runtime_backstop_for_manual_assembly():
    """不经 plan_assembly 手工组装 trainer 时，bind() 是唯一一道检查。"""
    controller = AdaptiveKLController(term="kl_k3")
    with pytest.raises(ValueError, match="绑定失败"):
        controller.bind({"kl_probe": _ProbeKL(name="kl_probe")})


def test_controller_alone_does_not_pull_in_the_reference_model():
    """控制器的 requires 刻意为空 —— 它不能成为 Reference 被构建的原因。

    它唯一的动作是改另一个组件的属性，从不碰 ``ref_logprobs``。如果哪天有人
    「为了自洽」给它加上这个声明，``model_reasons`` 就会指向一个根本没碰过
    那个字段的组件，把排查引偏。
    """
    plan = plan_with([AdaptiveKLController(term="kl_probe")], [(_ProbeKL(), 1.0)])
    assert plan.ok, conflicts_of(plan)
    assert plan.need_reference is False
    assert "reference" not in plan.model_reasons


def test_reference_is_credited_to_the_loss_term_not_the_controller():
    """反向断言：真正拉起 Reference 的是那个 KL 项。"""
    trainer = build_trainer(
        [{"type": "adaptive_kl", "term": "fixture_kl", "target_kl": 0.5}]
    )
    reasons = trainer.plan.model_reasons.get("reference", [])
    assert any("fixture_kl" in r for r in reasons), reasons
    assert not any("adaptive_kl" in r for r in reasons), reasons


# =====================================================================
# 更新规则：符号与算术
# =====================================================================
def test_beta_rises_when_kl_is_below_target():
    """target 低到不可能达到 -> kl - target 恒 > 0 -> β 必须变大。

    用不可能达到的 target 而不是 fixture 的真实 KL 值，是为了测**更新规则的符号**，
    而不是测 fixture 这一版随机数抽出来的 KL 是正是负。
    """
    trainer = build_trainer([
        {
            "type": "adaptive_kl",
            "term": "fixture_kl",
            "target_kl": -1.0e9,
            "step_size": 1.0,
            "beta_min": 0.0,
            "beta_max": 1.0e9,
        }
    ])
    before = kl_term(trainer).coef

    metrics = trainer.train_step(PROMPTS)

    after = kl_term(trainer).coef
    assert after > before, f"β 应当上升：{before} -> {after}"
    assert metrics["controller/fixture_kl/beta"] == pytest.approx(after)


def test_beta_falls_and_is_clamped_at_the_lower_bound():
    """target 高到不可能达到 -> β 一路掉到 beta_min 并被夹住。"""
    trainer = build_trainer([
        {
            "type": "adaptive_kl",
            "term": "fixture_kl",
            "target_kl": 1.0e9,
            "step_size": 1.0,
            "beta_min": 0.05,
            "beta_max": 1.0e9,
        }
    ])
    assert kl_term(trainer).coef == pytest.approx(1.0)  # 初值来自 YAML 的 coef

    metrics = trainer.train_step(PROMPTS)

    assert kl_term(trainer).coef == pytest.approx(0.05), "应当被 beta_min 夹住"
    assert metrics["controller/fixture_kl/at_bound"] == -1.0, (
        "顶到下界必须被报出来 —— 「β 卡住」和「KL 没在收敛」在曲线上长得一样"
    )


def test_beta_is_clamped_at_the_upper_bound_and_reports_it():
    """上界默认是 1.0 —— 很容易在没注意的时候把 β 夹住，所以要能看见。"""
    trainer = build_trainer([
        {
            "type": "adaptive_kl",
            "term": "fixture_kl",
            "target_kl": -1.0e9,
            "step_size": 1.0,
            "beta_min": 0.0,
            "beta_max": 2.0,
        }
    ])

    metrics = trainer.train_step(PROMPTS)

    assert kl_term(trainer).coef == pytest.approx(2.0), "应当被 beta_max 夹住"
    assert metrics["controller/fixture_kl/at_bound"] == 1.0


def test_inverted_beta_bounds_are_rejected_in_the_constructor():
    with pytest.raises(ValueError, match="beta_min"):
        AdaptiveKLController(term="kl_probe", beta_min=1.0, beta_max=0.1)


def test_non_positive_step_size_is_rejected():
    """step_size=0 的控制器永远不会动 —— 那是个固定 β 的配置，不该假装自适应。"""
    with pytest.raises(ValueError, match="step_size"):
        AdaptiveKLController(term="kl_probe", step_size=0.0)


def test_update_rule_matches_the_reported_kl_exactly():
    """不只测方向，测算术：β' = clip(β + η·(kl − target), min, max)。"""
    target, step, beta_min, beta_max = 0.5, 0.25, 0.0, 1.0e9
    trainer = build_trainer([
        {
            "type": "adaptive_kl",
            "term": "fixture_kl",
            "target_kl": target,
            "step_size": step,
            "beta_min": beta_min,
            "beta_max": beta_max,
        }
    ])
    before = kl_term(trainer).coef

    metrics = trainer.train_step(PROMPTS)

    kl = metrics["controller/fixture_kl/kl"]
    expected = min(max(before + step * (kl - target), beta_min), beta_max)
    assert kl_term(trainer).coef == pytest.approx(expected)
    assert metrics["controller/fixture_kl/kl_error"] == pytest.approx(kl - target)


def test_controller_metrics_are_finite():
    trainer = build_trainer([
        {"type": "adaptive_kl", "term": "fixture_kl", "target_kl": 0.02, "step_size": 0.5}
    ])
    metrics = trainer.train_step(PROMPTS)

    reported = {k: v for k, v in metrics.items() if k.startswith("controller/")}
    assert reported, "控制器必须在日志里留下痕迹"
    bad = {k: v for k, v in reported.items() if not math.isfinite(v)}
    assert not bad, f"控制器指标里有非有限值：{bad}"


def test_controller_reads_this_steps_metrics_and_reports_what_it_just_wrote():
    """钉住钩子相对聚合与日志的**位置** —— 它只有在这一个位置才对。

    三条断言各自对应一个位置约束：

    - 读到的 ``kl`` 必须等于本步日志里的 ``loss/fixture_kl/mean_kl``
      -> 钩子跑在**聚合之后**（跑在前面就读不到本步的指标）；
    - 日志里的 ``beta`` 必须等于刚刚写进损失项的那个值
      -> 上报走的是**就地写入 aggregated**，而不是 ``metrics()`` 轮询
      （轮询在钩子之前，报出来会慢一拍，而慢一拍的曲线看起来完全正常）；
    - 写出来的 ``beta`` 必须是由**本步这个 kl** 算出来的
      -> 把上面两条合起来，任何「读上一步的值再写本步」的实现都会在这里露馅。
    """
    target, step = 0.5, 0.25
    trainer = build_trainer([
        {
            "type": "adaptive_kl",
            "term": "fixture_kl",
            "target_kl": target,
            "step_size": step,
            "beta_min": 0.0,
            "beta_max": 1.0e9,     # 放开上界，免得被默认的 beta_max=1.0 夹住
        }
    ])
    before = kl_term(trainer).coef

    metrics = trainer.train_step(PROMPTS)

    assert metrics["controller/fixture_kl/kl"] == pytest.approx(
        metrics["loss/fixture_kl/mean_kl"]
    ), "控制器读到的 kl 必须是本步聚合出来的那个"

    after = kl_term(trainer).coef
    assert metrics["controller/fixture_kl/beta"] == pytest.approx(after), (
        "日志里的 β 必须就是刚写进损失项的那个值，而不是上一步的"
    )

    kl = metrics["loss/fixture_kl/mean_kl"]
    expected = min(max(before + step * (kl - target), 0.0), 1.0e9)
    assert after == pytest.approx(expected), "β 必须由本步的 kl 算出，而不是上一步的"


# =====================================================================
# fixed_kl：不修改，但照样上报
# =====================================================================
def test_fixed_kl_keeps_beta_and_still_reports_it():
    """固定 β 的语义就是「没人改它」—— 但两条曲线要能画在一起比较。"""
    trainer = build_trainer([{"type": "fixed_kl", "term": "fixture_kl"}])

    metrics = trainer.train_step(PROMPTS)

    assert kl_term(trainer).coef == pytest.approx(1.0)
    assert metrics["controller/fixture_kl/beta"] == pytest.approx(1.0)
    assert "controller/fixture_kl/kl_error" not in metrics, "固定 β 没有误差可言"


# =====================================================================
# checkpoint
# =====================================================================
def test_beta_survives_save_and_resume(tmp_path):
    """β 的轨迹就是自适应控制器的全部产物，resume 弹回初值 = 惩罚不连续。"""
    controllers = [
        {
            "type": "adaptive_kl",
            "term": "fixture_kl",
            "target_kl": 1.0e9,          # 保证掉到 beta_min，结果确定
            "step_size": 1.0,
            "beta_min": 0.05,
            "beta_max": 1.0e9,
        }
    ]
    first = build_trainer(controllers, save_dir=tmp_path)
    first.train_step(PROMPTS)
    expected = kl_term(first).coef
    assert expected == pytest.approx(0.05), "预置条件：β 必须已经离开初值"
    path = first.save_checkpoint()

    second = build_trainer(controllers, save_dir=tmp_path)
    assert kl_term(second).coef == pytest.approx(1.0), "预置条件：新 trainer 从 YAML 初值起步"

    second.resume(path)

    assert kl_term(second).coef == pytest.approx(expected), "β 没有被恢复"


def test_resume_refuses_a_checkpoint_bound_to_a_different_term(tmp_path):
    """cfg_hash 正常情况下已经拦住这种配对，但多一道便宜的防线值得。"""
    from core.base_checkpoint import TrainerState

    controller = AdaptiveKLController(term="kl_probe")
    controller.bind({"kl_probe": _ProbeKL(coef=0.01, name="kl_probe")})

    with pytest.raises(ValueError, match="语义不同"):
        controller.load_state_dict({"term": "kl_other", "coef": 0.5})


def test_controller_state_dict_is_empty_before_binding():
    """没绑定的控制器不该假装自己有状态 —— 否则会被当成「β 已恢复」。"""
    assert AdaptiveKLController(term="kl_probe").state_dict() == {}


def test_resume_detects_a_controller_count_mismatch(tmp_path):
    """数量对不上时必须报错，不能 zip 截断 —— 那会让某个 β 悄悄留在初值上。"""
    trainer = build_trainer(
        [{"type": "adaptive_kl", "term": "fixture_kl", "target_kl": 0.5}],
        save_dir=tmp_path,
    )
    state = trainer.state_dict()
    state.extra["controllers"] = []          # 模拟一个「少了控制器」的旧存档

    with pytest.raises(ValueError, match="控制器"):
        trainer._restore_controllers(state)
