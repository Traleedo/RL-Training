"""测试用的配置工厂。

两种模式刻意写成**只差 algorithm 与 reward 两块** —— 这正是整个框架想证明的事：
换算法就是改配置，不是改代码。

- ``grpo_like``：无 critic、无 reference、组采样、组内归一化
- ``ppo_like`` ：有 critic、有 reference、单采样、全局归一化、多 epoch

``tests/test_requires.py`` 会断言这两种配置推导出的模型清单不同 ——
即 ``plan_assembly`` 真的在起作用，而不是永远把三个模型都建出来。
"""

from __future__ import annotations

from typing import Any

from omegaconf import DictConfig, OmegaConf

__all__ = ["make_config", "overlay_fixture", "TINY"]

#: 微型模型与生成器的公共参数
TINY = {
    "vocab_size": 64,
    "d_model": 32,
    "nhead": 2,
    "n_layers": 1,
    "max_positions": 64,
}


def _base() -> dict[str, Any]:
    return {
        "model": {"name_or_path": "tiny-fixture", "dtype": "float32"},
        "actor": {"type": "fixture_tiny", **TINY},
        # 这两个 type 一直留着。要不要真的构建它们，由 plan_assembly 决定 ——
        # 配置里存在某一行并不等于那个模型会被加载，这是本框架的核心机制。
        "critic": {"type": "fixture_tiny_value", **TINY},
        "reference": {"type": "fixture_tiny_frozen", **TINY},
        "rollout": {
            "type": "fixture_tiny",
            "vocab_size": TINY["vocab_size"],
            "max_new_tokens": 3,
            "temperature": 1.0,
        },
        "optim": {
            "lr": 1.0e-3,
            "critic_lr": 1.0e-2,
            "weight_decay": 0.0,
            "grad_clip": 1.0,
            "lr_scheduler": "constant",
        },
        "loggers": [],
        "checkpointer": {"type": "local", "save_dir": "memory://ckpt", "every_n_steps": 0},
        "trainer": {"device": "cpu", "total_steps": 10, "seed": 42, "run_name": "fixture"},
    }


def _grpo_like() -> dict[str, Any]:
    return {
        "rollout": {"num_generations": 4},
        "reward": {
            "scorer": {"type": "fixture_response_mean"},
            "processors": [{"type": "fixture_group_normalize"}],
        },
        "algorithm": {
            # fixture_broadcast 的 requires 里没有 values -> 不构建 Critic
            "advantage": {"type": "fixture_broadcast"},
            "losses": [
                {"type": "fixture_policy_gradient", "weight": 1.0},
                {"type": "fixture_kl", "weight": 0.1},      # 需要 ref_logprobs -> 建 Reference
            ],
            "epochs": 2,
            "mini_batch_size": 4,
        },
    }


def _ppo_like() -> dict[str, Any]:
    return {
        "rollout": {"num_generations": 1},
        "reward": {
            "scorer": {"type": "fixture_response_mean"},
            "processors": [{"type": "fixture_global_normalize"}],
        },
        "algorithm": {
            # fixture_gae 需要 rollout_values -> 构建 Critic
            "advantage": {"type": "fixture_gae"},
            "losses": [
                {"type": "fixture_policy_gradient", "weight": 1.0},
                {"type": "fixture_kl", "weight": 0.1},
                {"type": "fixture_value", "weight": 0.5},   # 需要 values -> 也指向 Critic
            ],
            "epochs": 2,
            "mini_batch_size": 2,
        },
    }


_MODES = {
    "grpo_like": _grpo_like,
    "ppo_like": _ppo_like,
}


#: 真实配置里的 ``type`` -> fixture 里的镜像。**只换与模型加载有关的那几项**。
#:
#: 判据是「构造它会不会去碰磁盘上的权重」：actor / critic / reference / rollout
#: 各要一份 HF 权重，scorer 要那个 8B 奖励模型。其余（processor / advantage /
#: loss / controller）全是纯张量运算，**故意留成真实的** —— 于是这些端到端
#: 检查验的是真算法，只是配了一个两万参数的模型。
#: 键是**点号路径**，不是段名 —— scorer 挂在 ``reward.scorer`` 下面，
#: 写成 ``"scorer"`` 会静默匹配不到，然后那个 8B 奖励模型照样被下载。
#:
#: rollout 不在这张表里 —— 它的节点要整个换掉，见下面。
_MODEL_COMPONENTS = {
    "actor": {"hf_causal_lm": "fixture_tiny"},
    # 共享骨架那条路径要保住：hf_shared_value 依赖 needs_actor_backbone 注入，
    # 换成不自带 backbone 的 fixture_tiny_value 会把这条路径悄悄测没了。
    "critic": {"hf_shared_value": "fixture_tiny_shared_value", "hf_value": "fixture_tiny_value"},
    "reference": {"hf_frozen": "fixture_tiny_frozen"},
    "reward.scorer": {"hf_reward_model": "fixture_response_mean"},
}


def overlay_fixture(cfg: DictConfig, **overrides: Any) -> DictConfig:
    """把一份**真实配置**里的模型换成微型 fixture，其余原样保留。

    ``test_configs`` / ``verify_e2e`` 要断言的是「配置推导出的装配计划对不对」，
    而计划只由各组件的 ``requires`` / ``provides`` 决定 —— 与模型多大无关。
    但真配置现在指向 Qwen2.5-1.5B 与一个 8B 奖励模型，直接 ``RLTrainer(cfg)``
    会先下载十几个 GB。这个函数就是那道闸门：**算法是真的，模型是假的**。

    故意不做的事：不碰 ``algorithm`` / ``reward.processors``，也不碰 ``optim``。
    那些正是被测对象，替换掉就变成了自证。
    """
    cfg = OmegaConf.create(OmegaConf.to_container(cfg, resolve=True))

    for path, table in _MODEL_COMPONENTS.items():
        node = OmegaConf.select(cfg, path)
        if node is None or "type" not in node:
            # 配置里没有这一段 —— 正常（离线配置就没有 reward）。但**类型没被
            # 映射掉**意味着真模型会被加载，所以只有"整段缺席"才算无事发生。
            continue
        original = str(node.type)
        if original not in table:
            raise ValueError(
                f"{path}.type = {original!r} 没有 fixture 镜像。"
                f"新加了一种模型实现就要在这里补一行映射 —— 否则拿到真实配置的"
                f"离线检查会先下载几个 GB，然后报一个与真正原因无关的错。"
                f"已有映射：{sorted(table)}"
            )
        node.type = table[original]

    # rollout 整个换掉，而不是改几个键：真实节点带着 do_sample / recompute_logprobs
    # 这些 fixture 引擎不认识的构造参数，留着就是 TypeError。
    # 唯一需要保留的是 num_generations —— 它决定数据怎么分组，是**算法**的一部分。
    if cfg.get("rollout") is not None:
        cfg.rollout = {
            "type": "fixture_tiny",
            "vocab_size": TINY["vocab_size"],
            "max_new_tokens": 3,          # 微型 LM 的 max_positions 只有 64
            "num_generations": int(cfg.rollout.get("num_generations", 1)),
            "temperature": 1.0,
        }

    # 微型模型不认 bfloat16 之外的字段没关系，但 actor 的 fixture 要的是
    # vocab_size 这类构造参数（见 TinyPolicyActor 的签名）—— 直接铺上去。
    #
    # max_positions 单独放大到 512：TINY 里的 64 是给内存 fixture 配置用的，
    # 而真实配置喂的是 data/*.jsonl 里那些正常长度的句子 —— 用 64 会直接
    # 「序列长度 197 超过 max_positions 64」。位置嵌入表 512 × 32 依旧微不足道。
    for section in ("actor", "critic", "reference"):
        node = cfg.get(section)
        if node is not None and str(node.get("type", "")).startswith("fixture_tiny"):
            for key, value in TINY.items():
                node.setdefault(key, value)
            node.max_positions = max(int(node.max_positions), 512)

    if cfg.get("loggers"):
        # fixture 一律跑在内存里，不该因为某个配置开了 swanlab 就去连网。
        cfg.loggers = [{"type": "console", "every_n_steps": 1}]

    if overrides:
        cfg = OmegaConf.merge(
            cfg, OmegaConf.from_dotlist([f"{k}={v}" for k, v in overrides.items()])
        )
    return cfg


def make_config(mode: str = "grpo_like", **overrides: Any) -> DictConfig:
    """构造一个测试配置。

    ``overrides`` 是点号分隔的路径，例如
    ``make_config("grpo_like", **{"rollout.num_generations": 2})``。
    """
    if mode not in _MODES:
        raise ValueError(f"未知的模式 {mode!r}；可选 {sorted(_MODES)}")
    base = _base()
    cfg = OmegaConf.create(base)
    cfg = OmegaConf.merge(cfg, OmegaConf.create(_MODES[mode]()))
    if overrides:
        cfg = OmegaConf.merge(cfg, OmegaConf.from_dotlist([f"{k}={v}" for k, v in overrides.items()]))
    return cfg
