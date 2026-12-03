"""算法轴与基座轴的解耦 —— 守着「换算法」与「换基座」互不干扰这条主张。

``configs/`` 拆成 ``rl/`` 与 ``model/`` 之后，配置里出现了两条独立的轴：

    configs/rl/ppo.yaml                 只写 algorithm / reward / rollout
    configs/model/qwen2.5-1.5b.yaml     只写 model / actor / critic / reference / rollout

于是「换基座」不该碰算法配置，反过来也一样。这里把这件事变成可执行的断言。

顺带守着本批新加的共享骨架 critic。它最危险的失败模式是**静默**的：
把 ``copy.deepcopy`` 写成别名不会报任何错，只会让 value loss 的梯度悄悄改掉
策略的网络权重 —— loss 照样下降，ratio 照样正常，只是 PPO 早已不是 PPO。
所以这里逐条断言「复制」的可观察后果，而不是读一眼源码觉得对了。
"""

from __future__ import annotations

import importlib.util
from pathlib import Path

import pytest

from tests.test_configs import ALGORITHM_CONFIGS, OFFLINE_CONFIGS

ROOT = Path(__file__).resolve().parent.parent

ALL_CONFIGS = [*ALGORITHM_CONFIGS, *OFFLINE_CONFIGS]


def _load_train_script():
    """按路径加载 ``scripts/train.py`` —— scripts/ 不在 import 路径上。"""
    spec = importlib.util.spec_from_file_location(
        "train_script_under_test", ROOT / "scripts" / "train.py"
    )
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


# =====================================================================
# 换基座 = 换一个默认，或命令行 -m
# =====================================================================
@pytest.mark.parametrize("name", ALL_CONFIGS)
def test_model_override_leaves_no_keys_from_the_old_backbone(name):
    """``-m`` 换基座之后，配置里**不该留下旧基座的键**。

    这条防的是一个很容易踩的坑：把新基座 deep-merge 到已经展开好的配置上，
    旧基座多出来的键（fixture 的 ``vocab_size`` / ``d_model`` / ``nhead`` …）
    会原封不动地留下。``build()`` 把它们**原样当成构造参数**传给新组件，
    于是 ``hf_causal_lm`` 收到一个 ``vocab_size=`` 就 TypeError ——
    报错信息离真正的原因（合并方式不对）非常远。

    所以 ``-m`` 走的是「配方」而不是「覆写」：base + 选中的基座 + 算法自己的增量。
    """
    train = _load_train_script()
    cfg, _ = train.load_config_with_model(name, "qwen3-0.6b")

    # fixture 基座独有的键，一个都不该剩下
    leftovers = {"vocab_size", "d_model", "nhead", "n_layers", "max_positions"}
    for block in ("actor", "critic", "reference", "rollout"):
        present = leftovers & set(cfg[block].keys())
        assert not present, (
            f"{name}: 换成 qwen3-0.6b 之后 {block} 里还留着 fixture 的键 "
            f"{sorted(present)} —— 它们会被 build() 当成构造参数传下去。"
        )


@pytest.mark.parametrize("name", ALL_CONFIGS)
def test_model_override_keeps_the_algorithm_side(name):
    """换基座不能顺手把算法声明的键丢掉。

    ``rollout`` 是唯一被两条轴都写的块：基座给 ``type`` / ``max_new_tokens``，
    算法给 ``num_generations``。所以它必须是**按键** deep-merge，
    而不是整块替换 —— 整块替换会静默丢掉 ``num_generations``，
    于是 GRPO 悄悄退化成单采样，而配置看起来完全正常。
    """
    train = _load_train_script()
    baseline, _ = train.load_config_with_model(name, None)
    swapped, _ = train.load_config_with_model(name, "qwen3-0.6b")

    assert swapped.algorithm == baseline.algorithm
    # 离线配置没有 reward 块（它们不打分），两种情况下都该原样保持
    assert swapped.get("reward") == baseline.get("reward")
    assert swapped.rollout.get("num_generations") == baseline.rollout.get("num_generations")

    # 基座那一半也真的换掉了：不只是 ``model.name_or_path``，model/ 那几块
    # 都来自新的基座文件。断言的是**块的内容**而不是 ``actor.type`` 变了 ——
    # 默认链与 qwen3-0.6b 都是真实基座，``actor.type`` 两边都是
    # ``hf_causal_lm``，拿它当「换过了」的证据已经不成立。
    assert swapped.model.name_or_path == "Qwen/Qwen3-0.6B"
    assert swapped.actor.type == "hf_causal_lm"
    assert swapped.critic.type == "hf_shared_value"
    assert swapped.reference.type == "hf_frozen"
    assert swapped.rollout.type == "hf"


def test_find_config_accepts_both_spellings():
    """``ppo`` 与 ``rl/ppo`` 是同一个文件 —— 两种写法都得支持。"""
    from core.config import find_config

    configs = ROOT / "configs"
    assert find_config("ppo", configs) == find_config("rl/ppo", configs)
    assert find_config("sft", configs) == configs / "sft.yaml"
    assert find_config("model/qwen2.5-1.5b", configs) == configs / "model" / "qwen2.5-1.5b.yaml"


def test_find_config_lists_the_candidates_when_it_fails():
    """找不到时要报出候选，而不是一句「不存在」让使用者自己猜目录结构。"""
    from core.config import find_config

    with pytest.raises(FileNotFoundError) as excinfo:
        find_config("definitely_not_here", ROOT / "configs")

    message = str(excinfo.value)
    assert "ppo" in message, f"报错里没有列出可用配置：{message}"


# =====================================================================
# 基座里的 reward_model 段 -> scorer
# =====================================================================
def test_reward_model_scorer_without_a_base_config_gives_a_clear_error():
    """声明用 ``hf_reward_model`` 但基座没给 ``reward_model.name_or_path`` 时，
    要在**装配期**报出一句能看懂的话，而不是运行期的 KeyError。"""
    from engine.build import build_trainer
    from tests.fixtures.configs import make_config

    cfg = make_config("ppo_like", **{"reward.scorer.type": "hf_reward_model"})
    # fixture 基座里 reward_model.name_or_path 是 null —— 正是这里要模拟的情况
    from omegaconf import OmegaConf

    cfg = OmegaConf.merge(cfg, OmegaConf.create({"reward_model": {"name_or_path": None}}))

    with pytest.raises(ValueError, match="reward_model"):
        build_trainer(cfg)


# =====================================================================
# 共享骨架的 critic
# =====================================================================
def _shared_critic_trainer(*, only_value_loss: bool = False):
    from engine.build import build_trainer
    from tests.fixtures.configs import make_config

    cfg = make_config("ppo_like", **{"critic.type": "fixture_tiny_shared_value"})
    if only_value_loss:
        # 直接改，不走点号覆写：OmegaConf 的 dotlist 会把数字段当成列表下标，
        # 表达不出「列表第 0 项的那个键」。
        for node in cfg.algorithm.losses:
            node.weight = 1.0 if node.type == "fixture_value" else 0.0
    return build_trainer(cfg)


def test_shared_critic_copies_the_actor_backbone_rather_than_aliasing_it():
    """底座是 actor 底座的**复制**：值相等、对象不同、参数不共享。

    这三条合起来才等价于「deepcopy 生效了」。单看值相等是不够的 ——
    别名也满足值相等，而别名正是要防的那个 bug。
    """
    import torch

    trainer = _shared_critic_trainer()
    actor_module, critic_module = trainer.actor.module, trainer.critic.module

    assert actor_module is not critic_module, (
        "critic 的底座与 actor 是同一个对象 —— deepcopy 没生效"
    )

    left, right = actor_module.state_dict(), critic_module.state_dict()
    assert left.keys() == right.keys(), "结构不同，那就不是「复制」"
    assert all(torch.equal(left[k], right[k]) for k in left), (
        "critic 的底座初始值应当与 actor 逐元素相等 —— 它应当从策略的权重出发"
    )

    shared = {id(p) for p in trainer.actor.parameters()} & {
        id(p) for p in trainer.critic.parameters()
    }
    assert not shared, "actor 与 critic 共享了 nn.Parameter 对象 —— 梯度会互相污染"


def test_shared_critic_state_dict_keys_do_not_overlap_the_actors():
    """两者进的是**同一份** checkpoint 字典，键撞上会静默覆盖。

    前缀（``backbone.`` / ``value_head.``）不是装饰：actor 存的是
    ``model.xxx`` / ``lm_head.xxx``。撞键时权重形状往往还对得上，
    于是错误要到 loss 不下降才会被发现。
    """
    trainer = _shared_critic_trainer()
    overlap = set(trainer.actor.state_dict()) & set(trainer.critic.state_dict())
    assert not overlap, f"actor 与 critic 的 checkpoint 键重叠：{sorted(overlap)}"


def test_shared_critic_gradients_never_reach_the_actor():
    """把策略梯度项全部关掉、只留价值回归，跑一步 —— actor 一个参数都不该动。

    这是 deepcopy 与别名之间**行为上**的差别。如果底座是同一个对象，
    value loss 的梯度会顺着共享的张量改到策略的权重上，这条会红；
    而那个 bug 本身不会让任何别的测试失败。
    """
    import torch

    trainer = _shared_critic_trainer(only_value_loss=True)
    # 活下来的应当只剩价值回归 —— 否则这条测不到它想测的东西
    assert [t.name() for t, w in trainer.loss_terms if w] == ["fixture_value"]

    before = {
        name: p.detach().clone() for name, p in trainer.actor.named_parameters()
    }
    trainer.train_step(["甲", "乙"])

    moved = [
        name
        for name, p in trainer.actor.named_parameters()
        if not torch.equal(p.detach(), before[name])
    ]
    assert not moved, (
        f"只跑价值回归，actor 的参数却变了：{moved}。"
        f"critic 的梯度流回策略了 —— 底座多半是别名而不是副本。"
    )


def test_shared_critic_refuses_to_be_built_without_a_backbone():
    """注入没发生时必须硬失败。

    如果这个 fixture 在拿不到 backbone 时安静地自造一个，那么「注入没发生」
    这个 bug 会让上面所有测试**全部通过** —— 测试全绿而机制已死，
    是最不该被放过的一种绿灯。
    """
    from core.registry import build

    with pytest.raises(ValueError, match="backbone"):
        build("critic", {"type": "fixture_tiny_shared_value"})
