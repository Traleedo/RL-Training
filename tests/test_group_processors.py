"""GRPO 族的奖励处理链与无 critic 优势。

这个文件里最重要的一条是 ``test_not_rewriting_group_ids_loses_a_whole_group``：
它把「``dynamic_filter`` 过滤后必须重写 ``GROUP_IDS``」从一个注释变成可执行的事实。

不重写的后果比「破坏连续块契约」严重得多 —— ``group_by_prompt`` 的散射回退
路径用 ``n_groups`` 去匹配**原始 id**，于是匹配不到的那个位置返回**空组**，
而 id 偏大的那几行**永远不会被访问**。整组静默消失，只留一条 warning。
"""

from __future__ import annotations

import warnings

import pytest
import torch

from core import interfaces as F
from core.batch import Batch
from core.registry import build
from engine.assembly import plan_assembly

from components.advantages import BroadcastAdvantage
from components.processors import DynamicFilterProcessor, GroupNormalizeProcessor


def make_batch(rewards, n: int) -> Batch:
    """构造只带奖励处理链所需字段的批次。

    行序遵守 rollout 契约：组是连续块，``GROUP_IDS = arange(G).repeat_interleave(n)``。
    """
    values = torch.tensor(rewards, dtype=torch.float32)
    size = values.shape[0]
    assert size % n == 0
    return Batch(
        tensors={
            F.REWARDS: values,
            F.GROUP_IDS: torch.arange(size // n).repeat_interleave(n),
        },
        non_tensors={F.RESPONSE_TEXTS: [f"r{i}" for i in range(size)]},
        meta={F.NUM_GENERATIONS: n},
    )


# =====================================================================
# group_normalize
# =====================================================================
def test_group_normalize_centers_each_group():
    """每组的均值都被减掉 —— 组内相对好坏，而不是绝对好坏。"""
    batch = make_batch([0.0, 2.0, 10.0, 12.0], n=2)

    out = GroupNormalizeProcessor(divide_std=False).process(batch)

    assert out[F.REWARDS].tolist() == pytest.approx([-1.0, 1.0, -1.0, 1.0])


def test_group_normalize_divides_by_std_by_default():
    batch = make_batch([0.0, 1.0], n=2)

    out = GroupNormalizeProcessor().process(batch)

    # 两条样本时 std(unbiased=False) = 0.5，所以 ±0.5 / (0.5 + eps) ≈ ±1。
    # 容差是为了放过分母里那个 eps —— 它是刻意的，见下一条测试。
    assert out[F.REWARDS].tolist() == pytest.approx([-1.0, 1.0], rel=1e-4)


def test_eps_in_the_denominator_is_what_keeps_a_flat_group_finite():
    """组内奖励全同时 std == 0；没有 eps 就是 0/0 = NaN。

    而且 NaN 会顺着优势一路流进损失函数 —— 不是「这一步有点脏」，
    是整个参数集在第一次 ``optimizer.step()`` 之后全变 NaN。
    """
    batch = make_batch([0.5, 0.5], n=2)

    out = GroupNormalizeProcessor().process(batch)

    assert out[F.REWARDS].tolist() == [0.0, 0.0]
    assert torch.isfinite(out[F.REWARDS]).all()


def test_divide_std_false_keeps_the_difficulty_information():
    """Dr.GRPO 去掉 σ 的理由，做成可执行的事实。

    两个组：A 的组内差距是 1.0，B 只有 0.01。除以 σ 会把两者放大到同样的
    满量级 —— 于是「几乎全对」的 B 组里那点微小差异被当成信号。
    不除 σ 时 A 的优势幅度仍然是 B 的 100 倍，难度信息被保留下来。
    """
    batch = make_batch([0.0, 1.0, 0.0, 0.01], n=2)

    scaled = GroupNormalizeProcessor(divide_std=True).process(make_batch([0.0, 1.0, 0.0, 0.01], n=2))
    raw = GroupNormalizeProcessor(divide_std=False).process(batch)

    scaled_spread = [scaled[F.REWARDS][0:2].diff().abs().item(),
                     scaled[F.REWARDS][2:4].diff().abs().item()]
    raw_spread = [raw[F.REWARDS][0:2].diff().abs().item(),
                  raw[F.REWARDS][2:4].diff().abs().item()]

    # rel 放得比较宽：B 组的分母是 0.005 + eps，eps 在这里占比不可忽略。
    assert scaled_spread[0] == pytest.approx(scaled_spread[1], rel=1e-3), (
        "除以 σ 之后两组被拉到同一量级 —— 这正是 Dr.GRPO 要去掉的东西"
    )
    assert raw_spread[0] == pytest.approx(100.0 * raw_spread[1], rel=1e-3), (
        "不除 σ 时难度差异必须保留"
    )


def test_group_normalize_rejects_single_sample_groups():
    """num_generations=1 时组内标准差恒为 0，归一化会把整批奖励压成 0。"""
    batch = make_batch([0.0, 1.0], n=1)

    with pytest.raises(ValueError, match="num_generations"):
        GroupNormalizeProcessor().process(batch)


def test_group_normalize_rejects_a_ragged_batch():
    """样本数不能被组大小整除时，reshape 会静默把最后一行并进上一组。

    手工构造：``make_batch`` 自己就断言了整除，用它只会测到那个 assert。
    """
    batch = Batch(
        tensors={F.REWARDS: torch.tensor([0.0, 1.0, 2.0])},
        meta={F.NUM_GENERATIONS: 2},
    )

    with pytest.raises(ValueError, match="整除"):
        GroupNormalizeProcessor().process(batch)


def test_group_normalize_declares_itself_as_normalizing_even_without_std():
    """``divide_std=False`` 也仍然是 ``normalizes_rewards=True``。

    减均值本身已经改变了奖励语义。如果这时某个 advantage 又自己归一化一次，
    两处叠加依然会把优势压成噪声级 —— 冲突检查不能因为「只是没除 σ」就放过它。
    """
    assert GroupNormalizeProcessor().normalizes_rewards is True
    assert GroupNormalizeProcessor(divide_std=False).normalizes_rewards is True


def test_group_normalize_reports_degenerate_groups():
    """「有多少组的 σ 近似为零」是「这批 prompt 太容易/太难」的第一个信号。"""
    batch = make_batch([0.5, 0.5, 0.0, 1.0], n=2)
    processor = GroupNormalizeProcessor()

    processor.process(batch)

    assert processor.metrics()["group_normalize/degenerate_frac"] == pytest.approx(0.5)


# =====================================================================
# dynamic_filter
# =====================================================================
def test_dynamic_filter_drops_homogeneous_groups_only():
    """组内奖励全同的组（全对 / 全错）优势恒为 0，丢掉它们不损失信号。"""
    batch = make_batch([0.5, 0.5, 0.0, 1.0, 0.1, 0.9, 0.3, 0.3], n=2)

    out = DynamicFilterProcessor().process(batch)

    # 留下原来的第 1、2 组（奖励 [0,1] 与 [0.1,0.9]）
    assert out[F.REWARDS].tolist() == pytest.approx([0.0, 1.0, 0.1, 0.9])
    assert len(out) == 4


def test_dynamic_filter_rewrites_group_ids_so_no_group_is_lost():
    """过滤之后组仍然是连续块，且 id 从 0 重新连续编号。"""
    batch = make_batch([0.5, 0.5, 0.0, 1.0, 0.1, 0.9, 0.3, 0.3], n=2)

    out = DynamicFilterProcessor().process(batch)

    assert out[F.GROUP_IDS].tolist() == [0, 0, 1, 1]

    # 不重写 id 的话 group_by_prompt 会走散射回退路径并打 warning。
    # 这里断言它**没有**走那条路。
    with warnings.catch_warnings():
        warnings.simplefilter("error")
        groups = out.group_by_prompt(2)
    assert [len(g) for g in groups] == [2, 2]


def test_not_rewriting_group_ids_loses_a_whole_group():
    """把「为什么必须重写」做成可执行的事实。

    ``filter_groups`` 只按行选，id 会带空洞（这里留下的原 id 是 ``[1,1,2,2]``）。
    而 ``group_by_prompt`` 的散射回退是
    ``[select(gids == g) for g in range(n_groups)]``，``n_groups = 2``：

    - ``gids == 0`` 匹配不到任何行 -> 返回一个**空组**（长度为 0，
      后续任何 ``.mean()`` 都会得到 NaN）；
    - 原 id ``2`` 那两行**永远不会被访问** -> 整组静默消失。

    只打一条 warning，不报错。这就是 ``dynamic_filter`` 无条件重写 id 的理由。
    """
    batch = make_batch([0.5, 0.5, 0.0, 1.0, 0.1, 0.9, 0.3, 0.3], n=2)
    keep = torch.tensor([False, True, True, False])

    stale = batch.filter_groups(keep, 2)          # 故意不重写
    assert stale[F.GROUP_IDS].tolist() == [1, 1, 2, 2], "预置条件：id 确实带了空洞"

    with pytest.warns(UserWarning):
        groups = stale.group_by_prompt(2)

    assert [len(g) for g in groups] == [0, 2], (
        f"不重写 id 会得到一个空组、并整组丢掉两行，实际分组大小 {[len(g) for g in groups]}"
    )


def test_dynamic_filter_keeps_non_tensors_aligned():
    """响应文本必须跟着一起筛 —— 否则「第 i 条文本对应第 i 行」的契约就破了。"""
    batch = make_batch([0.5, 0.5, 0.0, 1.0], n=2)

    out = DynamicFilterProcessor().process(batch)

    assert out.non_tensors[F.RESPONSE_TEXTS] == ["r2", "r3"]


def test_dynamic_filter_can_return_an_empty_batch_without_raising():
    """丢空是正常现象（策略已经很擅长这批 prompt），不是异常。

    怎么处理空批次是 trainer 的决定 —— 见 rl_trainer 的空批次守卫。
    组件本身只负责「允许它变空」，不该在这里自作主张地保留一组没有信号的样本。
    """
    batch = make_batch([0.5, 0.5, 0.3, 0.3], n=2)

    out = DynamicFilterProcessor().process(batch)

    assert len(out) == 0
    assert out[F.GROUP_IDS].shape[0] == 0


def test_dynamic_filter_reports_the_drop_fraction():
    batch = make_batch([0.5, 0.5, 0.0, 1.0, 0.1, 0.9, 0.3, 0.3], n=2)
    processor = DynamicFilterProcessor()

    processor.process(batch)

    reported = processor.metrics()
    assert reported["dynamic_filter/groups_in"] == 4.0
    assert reported["dynamic_filter/groups_kept"] == 2.0
    assert reported["dynamic_filter/drop_frac"] == pytest.approx(0.5)


def test_dynamic_filter_requires_groups():
    """单采样时组内极差恒为 0，会把整个批次丢空 —— 那是配置错误，不是数据现象。"""
    batch = make_batch([0.0, 1.0], n=1)

    with pytest.raises(ValueError, match="num_generations"):
        DynamicFilterProcessor().process(batch)


def test_dynamic_filter_declares_that_it_changes_batch_size():
    """这个标志是 plan_assembly 检查链顺序的唯一依据。忘了它，检查就失效。"""
    assert DynamicFilterProcessor.changes_batch_size is True
    assert GroupNormalizeProcessor.changes_batch_size is False


# =====================================================================
# 链顺序：会丢样本的必须排在最前面
# =====================================================================
def plan_for(processors, *, advantage="fixture_broadcast"):
    return plan_assembly(
        processors=processors,
        advantage=build("advantage", {"type": advantage}),
        loss_terms=[(build("loss", {"type": "fixture_policy_gradient"}), 1.0)],
    )


def test_filter_before_normalize_is_accepted():
    plan = plan_for([DynamicFilterProcessor(), GroupNormalizeProcessor()])
    assert plan.ok, plan.conflicts


def test_normalize_before_filter_is_rejected():
    """顺序反了会把即将被丢掉的样本算进基线与标准差 —— 不会报错。"""
    plan = plan_for([GroupNormalizeProcessor(), DynamicFilterProcessor()])

    assert not plan.ok
    assert "顺序" in " ".join(plan.conflicts)
    with pytest.raises(ValueError, match="顺序"):
        plan.raise_if_invalid()


# =====================================================================
# broadcast 优势：GRPO 与 PPO 的分界线
# =====================================================================
def test_broadcast_replicates_the_reward_over_response_tokens():
    mask = torch.tensor([[0.0, 0.0, 1.0, 1.0], [0.0, 1.0, 1.0, 1.0]])
    batch = Batch(
        tensors={F.REWARDS: torch.tensor([2.0, -3.0]), F.RESPONSE_MASK: mask}
    )

    out = BroadcastAdvantage().compute(batch)

    assert out[F.ADVANTAGES].tolist() == [[0.0, 0.0, 2.0, 2.0], [0.0, -3.0, -3.0, -3.0]]


def test_broadcast_writes_nothing_outside_the_response_mask():
    """prompt 位置必须是精确的 0，不能是「碰巧很小」的数。"""
    mask = torch.tensor([[0.0, 1.0, 1.0, 0.0]])
    batch = Batch(
        tensors={F.REWARDS: torch.tensor([7.0]), F.RESPONSE_MASK: mask}
    )

    out = BroadcastAdvantage().compute(batch)

    assert out[F.ADVANTAGES][mask == 0].tolist() == [0.0, 0.0]


def test_broadcast_needs_no_values_so_no_critic_is_built():
    """GRPO 与 PPO 的唯一结构性差异就是这一行声明。

    去掉 ``rollout_values`` 依赖 -> ``plan_assembly`` 判定不需要 Critic ->
    一整个价值网络不会被加载。
    """
    plan = plan_for([GroupNormalizeProcessor()])

    assert F.ROLLOUT_VALUES not in plan.needed
    assert plan.need_critic is False
    assert "critic" not in plan.model_reasons


def test_broadcast_does_not_provide_returns():
    """没有价值网络就没有「价值回归目标」，硬塞一个 returns 会误导装配推导。"""
    assert F.RETURNS not in BroadcastAdvantage.provides
    assert BroadcastAdvantage.transient_requires == frozenset()
