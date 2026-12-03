"""随仓库交付的配置要真的能用。

这类测试防的是「文档漂移」：README 和 configs/ 里写着的东西，代码改了之后
没人跑，于是示例悄悄失效。所以这里**真的拿 configs/ 里的文件构造 trainer**，
而不是复制一份配置到测试里 —— 复制一份就失去了全部意义。

两条核心主张
-----------
1. ``test_every_config_differs_from_base_only_in_three_blocks``
   —— 算法差异不许泄漏到框架层。它比早先「ppo 与 grpo 两两比较」的版本更强：
   两两比较只能发现那一对之间的泄漏，而现在是**每个**配置都对 base 检查。

2. ``test_kl_variants_differ_from_ppo_in_exactly_one_leaf``
   —— 「换算法 = 改一行」的最直接证据。它比对的是**叶子路径集合**，所以
   「看起来只改了一个值、其实顺带动了别处」也会被抓住。

第 2 条依赖一个自写的 diff 工具（``_diff_paths``）而不是直接比字典：字典相等
只能回答「有没有差异」，回答不了「差异在哪几个叶子」。而下面的每一条断言都
是关于**差异的位置**的。
"""

from __future__ import annotations

from pathlib import Path

import pytest
from omegaconf import OmegaConf

from core import registry
from core.config import find_config, iter_algorithm_configs, load_config
from engine.rl_trainer import RLTrainer

CONFIGS = Path(__file__).resolve().parent.parent / "configs"

#: 允许在算法配置之间出现差异的顶层块。
#: 这个集合就是「框架层」与「算法层」的分界线 —— 出现在这里之外的差异，
#: 意味着有人把训练循环相关的键塞进了某个 YAML。
ALGORITHM_BLOCKS = {"algorithm", "reward", "rollout"}

#: 随仓库交付的全部算法配置。新增一个就要在这里加一行 ——
#: 否则它不会被上面任何一条不变量检查到（这本身就是一种静默失效）。
ALGORITHM_CONFIGS = [
    "ppo",
    "ppo_kl_k1",
    "ppo_kl_k2",
    "ppo_adaptive_kl",
    "grpo",
    "dr_grpo",
    "dapo",
    "gspo",
    # agentic：rollout 换成多轮工具调用，算法侧与 grpo 完全一致 ——
    # 「agentic 不是新算法」这句话由这张表来保证。
    "tool_agent",
]

#: 离线家族的配置。它们的「相位 A」是数据集而不是 rollout，所以差量天然会
#: 多出 ``data`` 一块 —— 这与「算法差异泄漏到框架层」是两件事，不该混在一个
#: 集合里检查。分开放，另一条不变量（下面）专门盯它们。
OFFLINE_CONFIGS = [
    "sft",
    "dpo",
]


def _diff_paths(left, right, path: str = "") -> set[str]:
    """返回两棵配置树中**取值不同**的叶子路径。

    叶子指的是不再往下拆的值（标量 / 字符串 / 已经写死的列表元素）。
    列表按索引对齐比较 —— 配置里的列表都是有序的，位置就是语义
    （losses 的顺序、processor 链的顺序都影响行为）。
    """
    if isinstance(left, dict) and isinstance(right, dict):
        out: set[str] = set()
        for key in set(left) | set(right):
            child = f"{path}.{key}" if path else str(key)
            if key not in left or key not in right:
                out.add(child)
            else:
                out |= _diff_paths(left[key], right[key], child)
        return out

    if isinstance(left, list) and isinstance(right, list):
        out = set()
        for index in range(max(len(left), len(right))):
            child = f"{path}[{index}]"
            if index >= len(left) or index >= len(right):
                out.add(child)
            else:
                out |= _diff_paths(left[index], right[index], child)
        return out

    return set() if left == right else {path}


def _load(name: str):
    """按名字加载配置：``ppo`` / ``rl/ppo`` / ``base`` / ``model/qwen2.5-1.5b`` 都行。

    走 ``find_config`` 而不是自己拼路径，是为了让「配置放在哪」这件事只有
    一份定义（``core/config.py``）—— 否则目录一改，这里就会悄悄读错文件。
    """
    return load_config(find_config(name, CONFIGS))


def _plain(node):
    return OmegaConf.to_container(node, resolve=True)


def _top_level_diff(left: dict, right: dict) -> set[str]:
    """两棵配置树顶层块中**取值不同**的那些键（只看顶层）。"""
    return {key for key in set(left) | set(right) if left.get(key) != right.get(key)}


@pytest.fixture(scope="module")
def base_cfg():
    return _load("base")


@pytest.fixture(scope="module")
def lineage():
    """算法配置的**默认链**合并结果：``base`` + ``model/qwen3-0.6b``。

    ``configs/`` 拆成算法轴与基座轴之后，``base.yaml`` 不再是唯一的公共祖先
    —— 它只剩 ``optim`` / ``loggers`` / ``checkpointer`` / ``trainer``，模型段
    搬去了 ``configs/model/``。所以「算法配置与公共部分差在哪」这个问题
    的正确答案是拿**整条默认链**去比，而不是拿 base 去比。

    这一份基座必须与**所有**配置的 ``defaults[1]`` 一致，否则两边会在 ``model``
    块上产生差量，把下面那条不变量弄成假红。所以 ``configs/rl/*.yaml`` 与
    ``sft.yaml`` / ``dpo.yaml`` 的默认基座都是 ``model/qwen3-0.6b``。

    这样比出来的差量更有意义：它恰好是「换算法会动的东西」。
    """
    return OmegaConf.merge(_load("base"), _load("model/qwen3-0.6b"))


# =====================================================================
# 继承
# =====================================================================
def test_defaults_are_resolved(base_cfg):
    """base.yaml 里的键应当被继承下来。"""
    grpo_cfg = _load("grpo")
    assert "optim" in grpo_cfg
    assert "actor" in grpo_cfg
    # auto = 有 CUDA 用 CUDA、否则 CPU（见 Trainer._resolve_device）。这条断言
    # 验的是**继承**，不是具体取值 —— 所以比的是「与 base 一致」。
    assert grpo_cfg.trainer.device == "auto"
    assert grpo_cfg.trainer.device == base_cfg.trainer.device


def test_own_keys_override_base():
    assert _load("grpo").rollout.num_generations == 8
    assert _load("ppo").rollout.num_generations == 1
    # 未被覆盖的键仍然来自 base
    assert _load("grpo").rollout.max_new_tokens == _load("ppo").rollout.max_new_tokens


def test_missing_config_reports_path(tmp_path):
    with pytest.raises(FileNotFoundError, match="配置文件不存在"):
        load_config(tmp_path / "nope.yaml")


def test_inheritance_cycle_is_detected(tmp_path):
    (tmp_path / "a.yaml").write_text("defaults: [b]\n", encoding="utf-8")
    (tmp_path / "b.yaml").write_text("defaults: [a]\n", encoding="utf-8")
    with pytest.raises(ValueError, match="环"):
        load_config(tmp_path / "a.yaml")


# =====================================================================
# 核心主张 1：算法差异不泄漏到框架层
# =====================================================================
@pytest.mark.parametrize("name", ALGORITHM_CONFIGS)
def test_every_config_differs_from_its_defaults_only_in_three_blocks(name, lineage):
    """**每一个**算法配置与它默认链的差量都必须局限在三块之内。

    这是「换基座不改算法」这条主张的守卫：``model/qwen2.5-1.5b`` -> ``model/qwen3-0.6b``
    只改默认链的第一项，算法配置一个字都不动。反过来说，如果哪个算法配置
    顺手改了 ``model`` / ``actor`` / ``critic`` 里的东西（比如把 base 写死成
    某个具体模型），那它就绑死在那个基座上了 —— 这条会红。

    差量必须**非空**：空的话说明这个配置什么都没改，测它就没意义了。
    """
    left, right = _plain(lineage), _plain(_load(name))
    differing = _top_level_diff(left, right)

    assert differing, f"{name}.yaml 与默认链完全一样，这个测试就失去意义了"
    assert differing <= ALGORITHM_BLOCKS, (
        f"{name}.yaml 在 {sorted(differing - ALGORITHM_BLOCKS)} 上与默认链不同了。"
        f"算法差异应当只体现在 {sorted(ALGORITHM_BLOCKS)} 里 —— "
        f"在别的块上有差量意味着这个配置绑死了某个基座或某套框架参数。"
    )


def test_every_algorithm_config_is_covered_by_the_helper():
    """``iter_algorithm_configs`` 必须覆盖 **每一个** 可跑的配置。

    目录拆成 ``rl/`` 与根目录之后，最危险的失败模式是「某个配置从搜索范围
    里掉出去」—— 它还在磁盘上、看起来一切正常，但 ``plan.py --all`` 不会打它，
    测试也不会跑它。全绿，而那个配置从未被执行过。

    所以这里不比对一份手写的清单，而是直接扫磁盘再与 helper 的结果对账。
    """
    on_disk = {path.resolve() for path in CONFIGS.glob("*.yaml")}
    on_disk |= {path.resolve() for path in (CONFIGS / "rl").glob("*.yaml")}
    on_disk -= {(CONFIGS / "base.yaml").resolve()}  # 公共部分，自己不是算法

    found = {path.resolve() for path in iter_algorithm_configs(CONFIGS)}

    assert on_disk == found, (
        f"configs/ 里可跑的配置与 iter_algorithm_configs 对不上：\n"
        f"  磁盘上有但不会被跑：{sorted(p.name for p in on_disk - found)}\n"
        f"  会去跑但磁盘上没有：{sorted(p.name for p in found - on_disk)}"
    )
    # 反向的保险：基座配置绝不能出现在算法清单里，否则 --all 会去训练一个
    # 只有模型段、没有 algorithm / losses 的文件，报一个与真正原因无关的错。
    assert not any(p.parent.name == "model" for p in found), (
        "iter_algorithm_configs 把基座配置当成算法配置了。"
    )


@pytest.mark.parametrize("name", OFFLINE_CONFIGS)
def test_offline_config_differs_only_in_data_algorithm_and_kind(name, lineage):
    """离线配置相对默认链的差量，恰好是 ``data`` / ``algorithm`` / ``trainer`` / ``optim``。

    - ``data`` 是它们的「相位 A」（RL 用 rollout 的地方）；
    - ``trainer.kind`` 是把它们分派到 ``OfflineTrainer`` 的那个键；
    - ``optim.lr`` 是家族级的学习率：SFT 1e-5、DPO 5e-7，与 RL 的 1e-6
      不在一个量级上。这是唯一允许动的框架块 —— 其它 optim 键（weight_decay /
      grad_clip / scheduler）仍然必须继承 base。

    ``trainer`` 块只允许差 ``kind`` 一个叶子 —— 允许整块差异等于给
    「有人往离线配置里塞了 total_steps 」留了后门，而那正是这条不变量要拦的。
    """
    differing = _top_level_diff(_plain(lineage), _plain(_load(name)))
    assert differing == {"data", "algorithm", "trainer", "optim"}, (
        f"{name}.yaml 与默认链的差量是 {sorted(differing)}，"
        f"期望恰好是 data / algorithm / trainer / optim。"
    )

    # optim 只许差 lr 这一个叶子；顺手把「只差 lr」也钉住，
    # 否则上面的集合断言会放过「整块 optim 被复制了一遍」的情况。
    left_optim = _plain(_load("base").optim)
    right_optim = _plain(_load(name).optim)
    optim_diff = {k for k in set(left_optim) | set(right_optim) if left_optim.get(k) != right_optim.get(k)}
    assert optim_diff <= {"lr"}, (
        f"{name}.yaml 的 optim 块差在 {sorted(optim_diff)}，只该差 lr。"
    )

    # run_name 是唯一另一个允许动的键：它**不参与配置指纹**
    # （_cfg_hash_payload 刻意只取会改变训练语义的部分），所以给它换个名字
    # 不会让 checkpoint 拒绝加载。除此之外 trainer 块多差一个键都要红。
    left = _plain(_load("base").trainer)
    right = _plain(_load(name).trainer)
    trainer_diff = {k for k in set(left) | set(right) if left.get(k) != right.get(k)}
    assert trainer_diff <= {"kind", "run_name"}, (
        f"{name}.yaml 的 trainer 块差在 {sorted(trainer_diff)}，"
        f"只该差 kind（和纯装饰性的 run_name）。"
    )
    assert _load(name).trainer.kind == "offline"


@pytest.mark.parametrize("name", ["grpo", "ppo"])
def test_rollout_block_differs_by_a_single_key(name, lineage):
    """rollout 块只差 ``num_generations`` —— 组采样是算法签名的一部分，
    但它不该顺带改动采样器的其它参数。

    这条同时守着两轴的正交性：``rollout`` 是唯一被**两轴都碰**的块（基座给
    ``type`` / ``max_new_tokens``，算法给 ``num_generations``），所以它必须
    是**按键** deep-merge，而不是整块替换 —— 整块替换会静默丢掉基座那一半。
    """
    left = _plain(lineage.rollout)
    right = _plain(_load(name).rollout)

    differing = {k for k in set(left) | set(right) if left.get(k) != right.get(k)}
    assert differing == {"num_generations"}
    # 基座给的键必须还在（deep-merge 不是整块覆盖）
    assert right["max_new_tokens"] == left["max_new_tokens"]


# =====================================================================
# 核心主张 2：换算法 = 改一行
# =====================================================================
def test_kl_variants_differ_from_ppo_in_exactly_one_leaf():
    """两个 KL 变体与 ppo.yaml 的差量必须是**恰好一个叶子**。

    这是「换算法 = 改配置」这句话最干净的证据：三个配置跑出三种不同训练
    语义，而它们的差量是 ``algorithm.losses[2].type`` 这一个字符串。

    比对叶子路径而不是整棵树，是为了抓住「看起来只改了一个值、其实顺带动了
    别处」—— 只比字典相等的话，那种情况同样会通过。
    """
    ppo = _plain(_load("ppo"))

    for name, expected_type in (("ppo_kl_k1", "kl_k1"), ("ppo_kl_k2", "kl_k2")):
        differing = _diff_paths(ppo, _plain(_load(name)))
        assert differing == {"algorithm.losses[2].type"}, (
            f"{name}.yaml 与 ppo.yaml 的差量是 {sorted(differing)}，"
            f"期望恰好是 {{'algorithm.losses[2].type'}}。"
        )
        assert _load(name).algorithm.losses[2].type == expected_type


def test_adaptive_kl_differs_from_ppo_by_exactly_one_block():
    """Adaptive-KL PPO 与 ppo.yaml 的差量必须是**恰好一个块**。

    这一条比上面那条更能说明问题：自适应 KL 换掉的不是某个损失项，而是
    「β 从哪来」这件事本身 —— 从超参数变成控制器。而它落在配置里的体积是
    一个 controllers 列表。
    """
    differing = _diff_paths(_plain(_load("ppo")), _plain(_load("ppo_adaptive_kl")))
    assert differing == {"algorithm.controllers"}, (
        f"差量是 {sorted(differing)}，期望恰好是 {{'algorithm.controllers'}}。"
        f"注意这一条同时断言了「其它一切逐字相同」—— 包括被控制器接管的那个"
        f"coef 初值（它仍然是 0.01，只是之后会被改写）。"
    )


def test_dr_grpo_differs_from_grpo_by_two_values():
    """Dr.GRPO = GRPO 去掉两处归一化。两处都是**已有组件的旋钮**，没有新代码。

    - ``divide_std: false`` —— 去掉难度偏置（在 processor 上）
    - ``reduction: seq_sum`` —— 去掉长度偏置（在 loss 上）
    """
    assert _diff_paths(_plain(_load("grpo")), _plain(_load("dr_grpo"))) == {
        "reward.processors[0].divide_std",
        "algorithm.losses[0].reduction",
    }


def test_dapo_adds_a_filter_without_touching_anything_else():
    """DAPO = GRPO 前面插一个 dynamic_filter，再把两个 loss 参数改掉。

    刻意**不用** ``_diff_paths``：那个函数按列表索引对齐，而这里 processor 链
    是「前面插了一个」，索引对齐之后会显示成
    ``processors[0].type: group_normalize -> dynamic_filter`` ——
    看起来像把归一化换成了过滤器，实际是过滤器插在了它前面。
    元素个数变化的列表上，按索引 diff 给出的结论是误导性的。

    所以这里按结构断言：链 = [dynamic_filter] + grpo 的链，且过滤器在场。
    """
    grpo, dapo = _load("grpo"), _load("dapo")

    # 链长正好 +1，且多出来的那个在**最前面**，后面原样保留。
    assert len(dapo.reward.processors) == len(grpo.reward.processors) + 1
    assert dapo.reward.processors[0].type == "dynamic_filter"
    assert (
        _plain(dapo.reward.processors)[1:] == _plain(grpo.reward.processors)
    ), "过滤器之后的部分必须与 grpo 逐字相同"

    # 两个 loss 参数的改动。
    dapo_loss = _plain(dapo.algorithm.losses[0])
    grpo_loss = _plain(grpo.algorithm.losses[0])
    assert dapo_loss.pop("clip_eps_low") == 0.2
    assert dapo_loss.pop("clip_eps_high") == 0.28, (
        "clip-higher：上界必须大于下界，否则就不是非对称裁剪了"
    )
    grpo_loss["reduction"] = dapo_loss["reduction"]
    assert dapo_loss == grpo_loss, "除了裁剪参数与归约，策略梯度项不该有别的差别"

    # KL 项：coef 置 0（DAPO 不用 KL）。后果由
    # test_dapo_config_does_not_build_a_reference 专门验证。
    assert dapo.algorithm.losses[1].coef == 0.0
    assert grpo.algorithm.losses[1].coef != 0.0


# =====================================================================
# 组件构成表 —— 本框架的核心主张就是「算法 = 哪些组件存在」
# =====================================================================
#: 配置名 -> (advantage, processors, losses, controllers)。
#: 这张表读起来就是每个算法的定义：**装配哪些组件**。
#: 它同时是一份「差异清单」和一份漂移警报 —— 有人往某个 YAML 里加了个组件
#: 却忘了它是新算法的一部分时，这里会红。
COMPONENT_TABLE = {
    "ppo": (
        "gae",
        ["global_normalize"],
        ["ppo_clip", "value_loss", "kl_k3"],
        [],
    ),
    "ppo_kl_k1": (
        "gae",
        ["global_normalize"],
        ["ppo_clip", "value_loss", "kl_k1"],
        [],
    ),
    "ppo_kl_k2": (
        "gae",
        ["global_normalize"],
        ["ppo_clip", "value_loss", "kl_k2"],
        [],
    ),
    "ppo_adaptive_kl": (
        "gae",
        ["global_normalize"],
        ["ppo_clip", "value_loss", "kl_k3"],
        ["adaptive_kl"],
    ),
    "grpo": ("broadcast", ["group_normalize"], ["policy_gradient", "kl_k3"], []),
    "dr_grpo": ("broadcast", ["group_normalize"], ["policy_gradient", "kl_k3"], []),
    "dapo": (
        "broadcast",
        ["dynamic_filter", "group_normalize"],
        ["policy_gradient", "kl_k3"],
        [],
    ),
    "gspo": ("broadcast", ["group_normalize"], ["gspo", "kl_k3"], []),
    "tool_agent": (
        "broadcast",
        ["group_normalize"],
        ["policy_gradient", "kl_k3"],
        [],
    ),
}


def test_component_table_covers_every_config():
    assert set(COMPONENT_TABLE) == set(ALGORITHM_CONFIGS)


@pytest.mark.parametrize("name", ALGORITHM_CONFIGS)
def test_config_assembles_exactly_the_tabled_components(name):
    """每个配置实际装配出来的组件，必须与表里写的一字不差。

    注意这里比对的是**注册名**（``node.type``），也就是 YAML 里写的那个字符串。
    这与「算法 = 哪些组件存在或不存在」这句话是同一件事的两种说法 ——
    所以这张表就是本框架的说明书，而这条测试保证说明书不会过期。
    """
    cfg = _load(name)
    expected_advantage, expected_processors, expected_losses, expected_controllers = (
        COMPONENT_TABLE[name]
    )

    assert cfg.algorithm.advantage.type == expected_advantage
    assert [p.type for p in cfg.reward.processors] == expected_processors
    assert [t.type for t in cfg.algorithm.losses] == expected_losses
    assert [c.type for c in cfg.algorithm.get("controllers", [])] == expected_controllers


def test_ppo_and_grpo_share_exactly_one_algorithm_component():
    """ppo 与 grpo 共用的算法组件**恰好是一个**：``kl_k3``。

    一开始我把这条写成「两者没有任何共用组件」，那是错的 —— 两个 loss 列表
    都含 kl_k3。而错的方向很有意思：它差点让一条看起来很强的断言通过了
    （把 isdisjoint 换成「交集大小 <= 1」，写错成 0 就会红，说明这个数值得写死）。

    真实结论比原来那句更说明问题：advantage（gae vs broadcast）与 processor
    （global_normalize vs group_normalize）**完全无交集** —— 这两个正是「谁是
    有 critic 的算法」与「优势从哪来」的分水岭。唯一共用的是 KL 锚，因为
    「别离参考模型太远」是两种算法都要的约束，与优势怎么算无关。

    这也顺带说明 kl_k3 是这个框架里**复用度最高**的算法组件：八个配置里
    六个都挂着它（dapo 挂的是 coef=0 的版本，dr_grpo/gspo 也在其中）。
    """
    ppo, grpo = COMPONENT_TABLE["ppo"], COMPONENT_TABLE["grpo"]

    assert ppo[0] != grpo[0], "advantage 必须不同（gae / broadcast 是分水岭）"
    assert set(ppo[1]).isdisjoint(grpo[1]), "processor 链必须无交集"
    assert set(ppo[2]) & set(grpo[2]) == {"kl_k3"}, (
        f"两个配置共用的 loss 组件是 {sorted(set(ppo[2]) & set(grpo[2]))}，"
        f"期望恰好是 kl_k3（KL 锚是两者都要的约束）"
    )
    # 反向确认表不是空的 —— 否则上面的 isdisjoint 会平凡成立。
    assert ppo[1] and grpo[1] and ppo[2] and grpo[2]


def test_kl_k3_is_the_most_reused_algorithm_component():
    """``kl_k3`` 出现在八个配置里的六个 —— 复用度最高的算法组件。

    这条不是装饰：它把「组件是积木」这句话变成一个可数的量。如果哪天
    kl_k3 被拆成六个各自的实现，或者被内联进别的项，这个数就会掉下来，
    那是一次真实的可复用性回退。
    """
    holders = sorted(
        name for name, (_, _, losses, _) in COMPONENT_TABLE.items() if "kl_k3" in losses
    )
    assert holders == [
        "dapo",
        "dr_grpo",
        "grpo",
        "gspo",
        "ppo",
        "ppo_adaptive_kl",
        "tool_agent",
    ], f"挂着 kl_k3 的配置变了：{holders}"

    # 没挂的两个正好是它的两个替换品。
    assert "kl_k3" not in COMPONENT_TABLE["ppo_kl_k1"][2]
    assert "kl_k3" not in COMPONENT_TABLE["ppo_kl_k2"][2]


# =====================================================================
# 引用的组件都真的存在
# =====================================================================
def _walk_types(node, path=""):
    if isinstance(node, dict):
        if "type" in node and isinstance(node["type"], str):
            yield path, node["type"]
        for key, value in node.items():
            yield from _walk_types(value, f"{path}.{key}" if path else str(key))
    elif isinstance(node, list):
        for index, value in enumerate(node):
            yield from _walk_types(value, f"{path}[{index}]")


def _category_for(path: str) -> str | None:
    """从配置路径猜出 category。这就是 YAML 节点名与注册表 category 的对应关系。"""
    head = path.split(".")[0].split("[")[0]
    if path.startswith("reward.processors"):
        return "processor"
    if path.startswith("reward.scorer"):
        return "scorer"
    # rollout.tools[*].type 是工具名，不是 rollout 后端名。少了这一条，
    # 工具名写错会被当成「rollout 后端未注册」，报错指向完全无关的地方。
    if path.startswith("rollout.tools"):
        return "tool"
    if path.startswith("algorithm.advantage"):
        return "advantage"
    if path.startswith("algorithm.controllers"):
        return "controller"
    if path.startswith("algorithm.losses"):
        return "loss"
    if path.startswith("loggers"):
        return "logger"
    return {
        "actor": "actor",
        "critic": "critic",
        "reference": "reference",
        "rollout": "rollout",
        "checkpointer": "checkpointer",
    }.get(head)


@pytest.mark.parametrize("name", ALGORITHM_CONFIGS)
def test_all_referenced_components_are_registered(name):
    """配置里写错一个组件名，应该在跑测试时就暴露，而不是等使用者跑到一半。

    这条扫描配置树里所有的 ``type`` 键，逐个查注册表 ——
    遍历是必要的，因为组件可以出现在任意嵌套层级。
    """
    # 与 trainer 启动时一样，先触发注册扇出。少了这一句，logger / checkpointer
    # 这些基础设施组件会因为「没人 import 过」而看起来像未注册。
    import components  # noqa: F401

    missing: list[str] = []
    checked = 0
    for path, type_name in _walk_types(_plain(_load(name))):
        category = _category_for(path)
        if category is None:
            continue
        checked += 1
        if not registry.is_registered(category, type_name):
            missing.append(f"{path}.type = {type_name!r}（category={category}）")

    assert missing == [], f"{name}.yaml 引用了未注册的组件：{missing}"
    assert checked, f"{name}.yaml 里没扫到任何组件，这条测试等于没跑"


# =====================================================================
# 真的能装配起来
# =====================================================================
def test_grpo_config_builds_without_critic():
    """GRPO 配置下 critic 那段配置**还在**，但 Critic 不会被构建。

    这正是「配置里存在某一行」与「那个模型会被加载」的区别。
    """
    grpo_cfg = _load("grpo")
    assert "critic" in grpo_cfg, "配置里应该留着 critic 那一段，用来证明这个机制"

    trainer = RLTrainer(grpo_cfg)
    assert trainer.critic is None
    assert trainer.reference is not None
    assert trainer.plan.need_critic is False


def test_ppo_config_builds_with_critic():
    trainer = RLTrainer(_load("ppo"))
    assert trainer.critic is not None
    assert trainer.reference is not None
    assert trainer.plan.need_critic is True


def test_dapo_config_does_not_build_a_reference():
    """DAPO 把 KL 项的 coef 置 0，于是**参考模型整个不被加载**。

    这是条件依赖最直接的一例：``coef == 0.0`` 触发该项 release(ref_logprobs)，
    plan_assembly 据此判定无人需要参考模型。配置里那一行还在，模型不建。
    """
    trainer = RLTrainer(_load("dapo"))
    assert trainer.critic is None, "DAPO 也是无 critic 的"
    assert trainer.reference is None, (
        "KL 项 coef=0 时应当释放 ref_logprobs 依赖，参考模型不该被构建。"
        "如果这里不为 None，说明 release 机制断了 —— 白加载一个模型，"
        "而且 train/ratio_first 会被 KL 项污染。"
    )


def test_adaptive_kl_config_binds_a_controller():
    """自适应 KL 配置真的把一个控制器挂上了对应的损失项。"""
    trainer = RLTrainer(_load("ppo_adaptive_kl"))
    assert len(trainer.controllers) == 1
    controller = trainer.controllers[0]
    assert controller.target_name == "kl_k3"
    # 控制器的 target 必须指向一个**存活**的损失项，且该项目的 coef 可写。
    assert controller.target_name in {term.name() for term, _ in trainer.loss_terms}


# =====================================================================
# 每个配置都能真的跑一步
# =====================================================================
#: agentic 配置要多一个**活着的沙箱**才能跑完一步（tools 构建时就会连地址，
#: 全轨迹 INFRA 时 rollout 直接报错 —— 这是刻意的：沙箱挂了必须立刻炸，
#: 而不是安静地拿一堆零奖励样本训练）。沙箱属于集成环境，不放进单元测试，
#: 由 scripts/verify_e2e.py 与手动冒烟覆盖。
RUNNABLE_CONFIGS = [name for name in ALGORITHM_CONFIGS if name != "tool_agent"]


@pytest.mark.parametrize("name", RUNNABLE_CONFIGS)
def test_every_config_runs_a_step(name):
    """配置能不能真的跑起来，只有跑一次才知道。

    这条覆盖了组件之间所有那些「静态检查看不到」的契约：字段在运行期是否
    真的被填充、形状是否对得上、归一化有没有被做两次。

    对 dapo.yaml 而言还有一层：动态采样可能把某个 batch 的组**全部**丢掉。
    那时 train_step 会返回 ``train/skipped_step = 1.0`` 而**不推进
    global_step** —— 这是正确行为，不是失败 (见 dapo.yaml 的注释)。
    所以这里接受两种结果，但要求它们各自自洽。
    """
    trainer = RLTrainer(_load(name))
    metrics = trainer.train_step(["甲", "乙", "丙", "丁"])

    if metrics.get("train/skipped_step") == 1.0:
        # 跳过的步：不许声称有进展，也不该有任何 loss 指标。
        assert trainer.global_step == 0, "跳过的一步不该推进 global_step"
        assert not [k for k in metrics if k.startswith("train/loss")], (
            "跳过的步不该报出 loss —— 它根本没算过 loss"
        )
        return

    # 非第一步的 ratio 必须精确为 1（首个 minibatch 的 old 与 current 是同一批
    # 参数算出来的）。这条能抓到「rollout_logprobs 被刷新了」这类错误。
    assert metrics["train/ratio_first"] == pytest.approx(1.0, abs=1e-5)
    assert metrics["train/loss"] == metrics["train/loss"]  # 不是 NaN
