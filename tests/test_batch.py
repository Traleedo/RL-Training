"""Batch 容器测试。

重点覆盖三类容易出事的地方：分组语义（顺序契约）、别名污染（改子 batch
不能影响父 batch）、以及 from_rollout 的对齐（response_mask 的 off-by-one）。
"""

from __future__ import annotations

import pytest
import torch

from core import interfaces as F
from core.batch import Batch
from core.tensor_ops import gather_token_logprobs


def make_batch(size: int = 6) -> Batch:
    return Batch(
        tensors={
            "x": torch.arange(size * 2, dtype=torch.float32).reshape(size, 2),
            F.RESPONSE_MASK: torch.ones(size, 2, dtype=torch.long),
        },
        non_tensors={"txt": [f"t{i}" for i in range(size)]},
        meta={"note": "hi"},
    )


# =====================================================================
# 不变量
# =====================================================================
def test_length_mismatch_rejected():
    with pytest.raises(ValueError, match="batch 维长度不一致"):
        Batch(
            tensors={"a": torch.zeros(3, 2)},
            non_tensors={"b": ["x", "y"]},
        )


def test_non_tensor_in_tensors_rejected():
    with pytest.raises(TypeError, match="应为 torch.Tensor"):
        Batch(tensors={"a": ["not a tensor"]})


def test_len_and_batch_size():
    assert len(make_batch(5)) == 5
    assert make_batch(5).batch_size == 5


def test_require_reports_missing_fields():
    batch = make_batch(2)
    batch.require("x")                       # 存在，不报错
    with pytest.raises(KeyError, match="需要字段"):
        batch.require(F.ADVANTAGES, who="my_component")


# =====================================================================
# select / filter 的别名隔离（防数据污染）
# =====================================================================
def test_select_returns_copy_not_view():
    """改子 batch 不能影响父 batch。

    如果 select 返回视图，就会产生跨 minibatch 的隐形数据污染 ——
    这类 bug 不会报错，只会让训练结果莫名其妙。
    """
    parent = make_batch(4)
    original = parent["x"].clone()

    child = parent.select(slice(0, 2))
    child["x"] = child["x"] + 100.0

    assert torch.equal(parent["x"], original), "父 batch 被污染了"


def test_select_non_tensors_follow_rows():
    parent = make_batch(4)
    child = parent.select(torch.tensor([3, 0]))
    assert child.non_tensors["txt"] == ["t3", "t0"]
    assert torch.equal(child["x"], parent["x"][[3, 0]])


def test_filter_by_bool_mask():
    batch = make_batch(4)
    mask = torch.tensor([True, False, True, False])
    assert batch.filter(mask).non_tensors["txt"] == ["t0", "t2"]


def test_filter_rejects_non_bool():
    with pytest.raises(TypeError, match="布尔"):
        make_batch(4).filter(torch.tensor([0, 1, 0, 1]))


# =====================================================================
# 分组
# =====================================================================
def test_repeat_interleave_then_group_by_prompt():
    """num_generations 的行序契约：组必须是连续块。"""
    batch = make_batch(3)
    expanded = batch.repeat_interleave(4)

    assert expanded.non_tensors["txt"] == [
        "t0", "t0", "t0", "t0", "t1", "t1", "t1", "t1", "t2", "t2", "t2", "t2",
    ]

    groups = expanded.group_by_prompt(4)
    assert len(groups) == 3
    for index, group in enumerate(groups):
        assert len(group) == 4
        assert group.non_tensors["txt"] == [f"t{index}"] * 4


def test_group_ids_are_contiguous_blocks():
    batch = make_batch(3).repeat_interleave(4)
    ids = batch.group_ids(4)
    assert torch.equal(ids, torch.tensor([0] * 4 + [1] * 4 + [2] * 4))


def test_group_by_prompt_uses_group_ids_when_shuffled():
    """group_ids 非连续时退化为散射分组，且要给出警告。

    现实触发场景：某个 processor 按奖励重排了行序。这时再假定「组是连续块」
    就会静默地把不同 prompt 的采样分到一组。
    """
    base = make_batch(4).repeat_interleave(2)       # 8 行，4 组
    labeled = Batch(
        tensors={**base.tensors, F.GROUP_IDS: torch.arange(4).repeat_interleave(2)},
        non_tensors=base.non_tensors,
    )
    order = torch.tensor([0, 2, 1, 3, 4, 6, 5, 7])  # 打乱组内顺序但保持组归属

    with pytest.warns(UserWarning, match="不是连续块"):
        groups = labeled.select(order).group_by_prompt(2)

    assert len(groups) == 4
    for group in groups:
        assert len(group) == 2


def test_group_view_rejects_ragged_group():
    """在残缺的组上做组内统计必须快速失败，而不是给出错误统计量。"""
    batch = make_batch(6).repeat_interleave(2)      # 12 行
    with pytest.raises(ValueError, match="不能被组大小"):
        batch.group_view(torch.zeros(12, 3), group_size=5)


def test_group_view_shape():
    batch = make_batch(4).repeat_interleave(3)
    view = batch.group_view(torch.arange(12).float(), group_size=3)
    assert view.shape == (4, 3)


def test_filter_groups_expands_to_rows():
    batch = make_batch(4).repeat_interleave(2)      # 8 行，4 组
    keep = torch.tensor([True, False, True, False])
    filtered = batch.filter_groups(keep, group_size=2)
    assert len(filtered) == 4
    assert filtered.non_tensors["txt"] == ["t0", "t0", "t2", "t2"]


# =====================================================================
# 复制 / 拼接 / 切分
# =====================================================================
def test_repeat_tiles_whole_batch():
    batch = make_batch(2)
    assert batch.repeat(2).non_tensors["txt"] == ["t0", "t1", "t0", "t1"]


def test_concat_strict_rejects_differing_fields():
    a = Batch(tensors={"x": torch.zeros(2, 1), "extra": torch.zeros(2, 1)})
    b = Batch(tensors={"x": torch.zeros(2, 1)})
    with pytest.raises(ValueError, match="独有字段"):
        Batch.concat([a, b], strict=True)


def test_concat_non_strict_intersects_fields():
    a = Batch(tensors={"x": torch.zeros(2, 1), "extra": torch.zeros(2, 1)})
    b = Batch(tensors={"x": torch.ones(2, 1)})
    with pytest.warns(UserWarning, match="丢弃"):
        merged = Batch.concat([a, b], strict=False)
    assert set(merged.tensors) == {"x"}
    assert len(merged) == 4


def test_split_sizes_and_remainder():
    batch = make_batch(7)
    parts = batch.split(3)                       # 3 + 3 + 1
    assert [len(p) for p in parts] == [3, 3, 1]


def test_split_drop_last():
    batch = make_batch(7)
    parts = batch.split(3, drop_last=True)
    assert [len(p) for p in parts] == [3, 3]


def test_split_shuffle_covers_every_row_once():
    batch = make_batch(6)
    parts = batch.split(2, shuffle=True, seed=7)
    seen = [t for part in parts for t in part.non_tensors["txt"]]
    assert sorted(seen) == ["t0", "t1", "t2", "t3", "t4", "t5"]
    assert seen != ["t0", "t1", "t2", "t3", "t4", "t5"], "应该被打乱"


def test_split_warns_when_breaking_groups():
    batch = make_batch(5).repeat_interleave(3)   # 15 行
    batch.meta[F.NUM_GENERATIONS] = 3
    with pytest.warns(UserWarning, match="分组会被切散"):
        batch.split(6)


# =====================================================================
# 写保护与释放
# =====================================================================
def test_freeze_blocks_writes():
    """冻结是保证 PPO 第 2 个 epoch 的 old_logprobs 不被刷新的第二道防线。"""
    batch = make_batch(2).freeze([F.ROLLOUT_LOGPROBS])
    with pytest.raises(KeyError, match="已冻结"):
        batch[F.ROLLOUT_LOGPROBS] = torch.zeros(2, 2)


def test_unfreeze_allows_writes_again():
    batch = make_batch(2).freeze(["x"]).unfreeze(["x"])
    batch["x"] = torch.zeros(2, 2)          # 不该抛错


def test_drop_removes_field_and_unfreezes():
    batch = make_batch(2)
    batch[F.ROLLOUT_VALUES] = torch.zeros(2, 2)
    batch.freeze([F.ROLLOUT_VALUES])
    batch.drop(F.ROLLOUT_VALUES)
    assert F.ROLLOUT_VALUES not in batch
    assert F.ROLLOUT_VALUES not in batch.frozen


# =====================================================================
# from_rollout 的对齐
# =====================================================================
def test_from_rollout_left_pads_prompts():
    prompt_ids = [torch.tensor([1, 2]), torch.tensor([3, 4, 5])]
    response_ids = [torch.tensor([6, 7]), torch.tensor([8])]
    batch = Batch.from_rollout(prompt_ids, response_ids, num_generations=1)

    assert batch[F.INPUT_IDS].shape == (2, 5)          # max_prompt 3 + max_response 2

    # 左 padding：短 prompt 左边补 pad
    assert batch[F.INPUT_IDS][0].tolist() == [0, 1, 2, 6, 7]
    assert batch[F.INPUT_IDS][1].tolist() == [3, 4, 5, 8, 0]

    # attention_mask 在真实 token 上为 1
    assert batch[F.ATTENTION_MASK][0].tolist() == [0, 1, 1, 1, 1]
    assert batch[F.ATTENTION_MASK][1].tolist() == [1, 1, 1, 1, 0]

    # response_mask 只在生成 token 上为 1
    assert batch[F.RESPONSE_MASK][0].tolist() == [0, 0, 0, 1, 1]
    assert batch[F.RESPONSE_MASK][1].tolist() == [0, 0, 0, 1, 0]


def test_from_rollout_group_ids():
    """两个 prompt、每个采样 3 次 -> 组是连续块，group_ids = [0,0,0,1,1,1]。"""
    prompt_ids, response_ids = [], []
    for prompt, response in ((torch.tensor([1]), torch.tensor([3])),
                             (torch.tensor([2]), torch.tensor([4]))):
        for _ in range(3):
            prompt_ids.append(prompt)
            response_ids.append(response)

    batch = Batch.from_rollout(prompt_ids, response_ids, num_generations=3)
    assert batch[F.GROUP_IDS].tolist() == [0, 0, 0, 1, 1, 1]


def test_from_rollout_rejects_incomplete_groups():
    with pytest.raises(ValueError, match="整除"):
        Batch.from_rollout(
            [torch.tensor([1])] * 3, [torch.tensor([2])] * 3, num_generations=2
        )


def test_logprob_alignment_is_single_source_of_truth():
    """gather_token_logprobs 的输出与 input_ids 位置对齐，不需要调用方再 shift。

    位置 i 的 logprob = log_softmax(logits[i-1])[input_ids[i]]。
    这是全仓库唯一的 shift 发生地（见 core.tensor_ops 的说明）。
    """
    torch.manual_seed(0)
    vocab, length = 7, 5
    logits = torch.randn(2, length, vocab)
    input_ids = torch.randint(0, vocab, (2, length))

    out = gather_token_logprobs(logits, input_ids)

    # 手工复算位置 3 的 logprob
    expected = torch.log_softmax(logits[:, 2, :], dim=-1).gather(
        -1, input_ids[:, 3].unsqueeze(-1)
    ).squeeze(-1)
    assert torch.allclose(out[:, 3], expected, atol=1e-6)

    # 位置 0 没有「前一个位置」，填 0
    assert torch.equal(out[:, 0], torch.zeros(2))
