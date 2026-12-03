"""数据集层：编码、对齐、过滤、取样游标、按组切分。

这一层最容易出的不是崩溃，而是**看起来正常**的偏差：
对齐差一列、样本顺序每次不同、半个对被切散、Δ=0 的样本混在里面。
所以下面每一条断言都对应一种「不会报错但结果不对」的失败方式。
"""

from __future__ import annotations

import json

import pytest
import torch

from core import interfaces as F
from core.base_dataset import BaseDataset
from core.batch import Batch
from data.datasets import PreferenceDataset, SFTDataset
from tests.fixtures.datasets import (
    DEMO_PREFERENCE,
    DEMO_SFT,
    FixturePreferenceDataset,
    FixtureSFTDataset,
    fixture_preference_dataset,
    fixture_sft_dataset,
)
from tests.fixtures.tok import FakeTokenizer


@pytest.fixture
def tokenizer() -> FakeTokenizer:
    return FakeTokenizer(vocab_size=64)


def write_jsonl(tmp_path, rows, name="data.jsonl"):
    path = tmp_path / name
    with path.open("w", encoding="utf-8") as handle:
        for row in rows:
            handle.write(json.dumps(row, ensure_ascii=False) + "\n")
    return path


def write_json(tmp_path, payload, name="data.json"):
    path = tmp_path / name
    path.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")
    return path


# ======================================================================
# 注册与契约
# ======================================================================
def test_both_dataset_backends_are_registered():
    from core.registry import is_registered

    assert is_registered("dataset", "sft")
    assert is_registered("dataset", "preference")


def test_dataset_category_is_legal():
    """``dataset`` 必须在 _VALID_CATEGORIES 里。

    少了这一句，``@register("dataset", ...)`` 会在 **import 时**抛
    「未知的 category」—— 而 conftest 是 eager import 的，整个测试套件起不来。
    """
    from core.registry import _VALID_CATEGORIES

    assert "dataset" in _VALID_CATEGORIES


def test_dataset_requires_nothing():
    """数据集是 Batch 的**起点**，不读任何字段。

    这条保证了它永远不可能是「某个模型被加载」的理由 —— 否则一个数据集组件
    就能把 Reference 拉起来，而那显然说不通。
    """
    assert FixtureSFTDataset.requires == frozenset()
    assert F.REWARDS not in FixtureSFTDataset.provides
    assert F.ROLLOUT_LOGPROBS not in FixtureSFTDataset.provides


def test_dataset_output_fields_match_the_contract():
    """SFT 恰好提供对齐契约；偏好数据**多一个** ``preference``。

    这一个字段的差别是装配层能看见的全部差别：DPO 的损失 require 了
    ``preference``，而这里是它唯一的提供方。如果 PREFERENCE 被塞进
    ``DATASET_OUTPUT_FIELDS``，SFT 数据集也会声称提供它 —— 于是
    「SFT 数据 + DPO 损失」会一路通过装配检查，直到第一步训练时才炸在
    「Batch 里没有 preference」上。
    """
    assert FixtureSFTDataset.provides == F.DATASET_OUTPUT_FIELDS
    assert FixturePreferenceDataset.provides == F.DATASET_OUTPUT_FIELDS | {F.PREFERENCE}
    assert F.PREFERENCE not in F.DATASET_OUTPUT_FIELDS


def test_group_size():
    assert FixtureSFTDataset().group_size == 1
    assert FixturePreferenceDataset().group_size == 2


def test_base_dataset_is_abstract():
    with pytest.raises(TypeError):
        BaseDataset()  # type: ignore[abstract]


# ======================================================================
# 分词器注入
# ======================================================================
def test_build_batch_before_bind_tokenizer_fails_loudly():
    """没绑定分词器时要给出一条说人话的错误。

    裸 ``AttributeError: 'NoneType' object has no attribute ...`` 会让人
    以为是分词器本身有问题，而不是「绑定这一步漏了」。
    """
    dataset = fixture_sft_dataset()
    with pytest.raises(RuntimeError, match="bind_tokenizer"):
        dataset.build_batch([0])


def test_bind_tokenizer_is_idempotent(tokenizer):
    dataset = fixture_sft_dataset()
    dataset.bind_tokenizer(tokenizer)
    dataset.bind_tokenizer(tokenizer)
    assert len(dataset.build_batch([0])) == 1


# ======================================================================
# 真实的 JSONL 读取（fixture 走内存，这里走文件）
# ======================================================================
def test_sft_reads_a_real_jsonl_file(tmp_path, tokenizer):
    path = write_jsonl(tmp_path, [
        {"prompt": "甲", "response": "一"},
        {"prompt": "乙", "response": "二"},
    ])
    dataset = SFTDataset(source={"type": "file", "path": str(path)})
    dataset.bind_tokenizer(tokenizer)
    assert len(dataset) == 2
    batch = dataset.build_batch([0, 1])
    assert len(batch) == 2
    assert batch.non_tensors[F.PROMPT_TEXTS] == ["甲", "乙"]


def test_jsonl_field_mapping(tmp_path, tokenizer):
    """字段名可配置 —— 真实数据集很少正好叫 prompt/response。"""
    path = write_jsonl(tmp_path, [{"instruction": "甲", "output": "一"}])
    dataset = SFTDataset(
        source={"type": "file", "path": str(path)},
        prompt_field="instruction", response_field="output",
    )
    dataset.bind_tokenizer(tokenizer)
    assert len(dataset.build_batch([0])) == 1


def test_missing_field_is_dropped_and_reported(tmp_path, tokenizer):
    path = write_jsonl(tmp_path, [
        {"prompt": "甲", "response": "一"},
        {"prompt": "乙"},                       # 缺 response
        {"prompt": "", "response": "三"},       # 空 prompt
    ])
    dataset = SFTDataset(source={"type": "file", "path": str(path)})
    dataset.bind_tokenizer(tokenizer)
    assert len(dataset) == 1
    assert dataset.metrics()["data/dropped/prompt 或 response 为空"] == 2


def test_file_not_found_message_mentions_cwd(tmp_path):
    with pytest.raises(FileNotFoundError, match="不存在"):
        SFTDataset(source={"type": "file", "path": str(tmp_path / "nope.jsonl")})


def test_invalid_json_reports_line_number(tmp_path):
    path = tmp_path / "bad.jsonl"
    path.write_text('{"prompt": "a", "response": "b"}\n不是 json\n', encoding="utf-8")
    with pytest.raises(ValueError, match=":2"):
        SFTDataset(source={"type": "file", "path": str(path)})


def test_duplicate_lines_are_dropped(tmp_path, tokenizer):
    """重复样本会以更高权重进梯度 —— 而症状只是「训得比预期偏」。

    JSONL 里的重复行几乎总是导出脚本写重了，属于该拦下的那类。
    """
    row = {"prompt": "甲", "response": "一"}
    path = write_jsonl(tmp_path, [row, dict(row), {"prompt": "乙", "response": "二"}])
    dataset = SFTDataset(source={"type": "file", "path": str(path)})
    dataset.bind_tokenizer(tokenizer)
    assert len(dataset) == 2
    assert dataset.metrics()["data/dropped/重复行"] == 1


def test_empty_dataset_raises(tmp_path):
    path = write_jsonl(tmp_path, [])
    with pytest.raises(ValueError, match="没有任何可用样本"):
        SFTDataset(source={"type": "file", "path": str(path)})


# ======================================================================
# 整份 JSON 数组（来源自动探测：内容以 [ 开头按数组读，不看扩展名）
# ----------------------------------------------------------------------
# 与 JSONL 只差「文件怎么切成一堆对象」：那边一行一个，这边一份 ``[...]``。
# 所以下面只测切法、去重键与错误信息；过滤、编码、成 Batch 全部继承自 jsonl 侧，
# 由上面对应的用例覆盖。
# ======================================================================
def test_sft_reads_a_json_array(tmp_path, tokenizer):
    path = write_json(tmp_path, [
        {"prompt": "甲", "response": "一"},
        {"prompt": "乙", "response": "二"},
    ])
    dataset = SFTDataset(source={"type": "file", "path": str(path)})
    dataset.bind_tokenizer(tokenizer)
    assert len(dataset) == 2
    batch = dataset.build_batch([0, 1])
    assert batch.non_tensors[F.PROMPT_TEXTS] == ["甲", "乙"]


def test_preference_keeps_the_paired_contract(tmp_path, tokenizer):
    """``provides`` 与 ``group_size`` 必须与 JSONL 版逐字相同。

    DPO 能不能被装配出来，唯一依据就是 ``provides`` 里有没有 ``preference``；
    换了文件格式却把这个契约弄丢，等于换了个算法。
    """
    path = write_json(tmp_path, [{"prompt": "甲", "chosen": "好", "rejected": "坏"}])
    dataset = PreferenceDataset(source={"type": "file", "path": str(path)})
    dataset.bind_tokenizer(tokenizer)
    assert dataset.group_size == 2
    assert dataset.provides == F.DATASET_OUTPUT_FIELDS | {F.PREFERENCE}
    assert len(dataset.build_batch([0])) == 2


def test_json_duplicates_are_dropped_by_content(tmp_path, tokenizer):
    """数组里的重复元素按**内容**去重 —— 这里没有「原始行文本」可用。

    ``sort_keys=True`` 让键序不同的同一条样本也算重复，否则
    ``{"a":1,"b":2}`` 与 ``{"b":2,"a":1}`` 会双双留下。
    """
    row = {"prompt": "甲", "response": "一"}
    path = write_json(tmp_path, [row, dict(row), {"response": "一", "prompt": "甲"},
                                 {"prompt": "乙", "response": "二"}])
    dataset = SFTDataset(source={"type": "file", "path": str(path)})
    dataset.bind_tokenizer(tokenizer)
    assert len(dataset) == 2
    assert dataset.metrics()["data/dropped/重复行"] == 2


def test_json_object_file_is_a_single_row(tmp_path):
    """来源层按**内容**探测，不看扩展名：单行 JSON 对象就是一行 JSONL。

    旧实现的 ``.json`` 后端强制顶层数组、否则报错；统一流之后没有
    「json 后端」了——一个对象恰好也是合法的一行 JSONL，直接读进来。
    """
    path = write_json(tmp_path, {"prompt": "甲", "response": "一"})
    dataset = SFTDataset(source={"type": "file", "path": str(path)})
    assert len(dataset) == 1


def test_json_invalid_json_reports_the_path(tmp_path):
    path = tmp_path / "bad.json"
    path.write_text("[{\"prompt\": \"甲\"", encoding="utf-8")
    with pytest.raises(ValueError, match="不是合法的 JSON"):
        SFTDataset(source={"type": "file", "path": str(path)})


def test_json_element_that_is_not_an_object_gets_a_position(tmp_path):
    """数组里混进一个字符串时，报错要指出是**第几个**元素。"""
    path = write_json(tmp_path, [{"prompt": "甲", "response": "一"}, "跑题"])
    with pytest.raises(ValueError, match=r"\[1\]"):
        SFTDataset(source={"type": "file", "path": str(path)})


# ======================================================================
# 偏好数据特有的过滤
# ======================================================================
def test_chosen_equal_rejected_is_dropped(tmp_path, tokenizer):
    """``Δ = 0`` 的样本 loss 恒为 log 2、梯度是纯噪声。

    它不会让训练差很多，但会让「loss 为什么降不下去」变成一个查不到的原因。
    """
    path = write_jsonl(tmp_path, [
        {"prompt": "甲", "chosen": "一样", "rejected": "一样"},
        {"prompt": "乙", "chosen": "更好", "rejected": "更差"},
    ])
    dataset = PreferenceDataset(source={"type": "file", "path": str(path)})
    dataset.bind_tokenizer(tokenizer)
    assert len(dataset) == 1
    assert dataset.metrics()["data/dropped/chosen == rejected"] == 1


def test_preference_row_encodes_both_sides(tmp_path, tokenizer):
    path = write_jsonl(tmp_path, [{"prompt": "甲", "chosen": "好", "rejected": "坏"}])
    dataset = PreferenceDataset(source={"type": "file", "path": str(path)})
    dataset.bind_tokenizer(tokenizer)
    batch = dataset.build_batch([0])
    assert len(batch) == 2
    chosen_ids = batch.tensors[F.INPUT_IDS][0]
    rejected_ids = batch.tensors[F.INPUT_IDS][1]
    assert not torch.equal(chosen_ids, rejected_ids)


# ======================================================================
# 对齐：必须与 rollout 走同一条路径
# ======================================================================
def test_alignment_follows_the_rollout_contract(tokenizer):
    """prompt 左 padding、response 右 padding，``response_mask`` 只盖住 response。

    这是 ``Batch.from_rollout`` 的契约。离线侧如果另写一条 padding 路径，
    差一列不会报错，只会让 loss 与 RL 侧对不上。
    """
    dataset = fixture_sft_dataset()
    dataset.bind_tokenizer(tokenizer)
    batch = dataset.build_batch([0, 1, 2])

    mask = batch[F.RESPONSE_MASK]
    attention = batch[F.ATTENTION_MASK]
    lengths = batch.non_tensors[F.PROMPT_LENGTHS]
    max_prompt = max(lengths)

    for i, prompt_len in enumerate(lengths):
        # 1. prompt 是**右对齐**的：左边那段是 pad，attention 为 0
        assert attention[i, : max_prompt - prompt_len].sum() == 0
        assert attention[i, max_prompt - prompt_len : max_prompt].all()

        # 2. response 一律从第 max_prompt 列开始 —— 这正是「所有 prompt 右对齐，
        #    生成从同一列继续」的含义
        assert mask[i, :max_prompt].sum() == 0
        response_len = int(mask[i].sum())
        assert response_len > 0

        # 3. attention 恰好盖住 prompt + response，多一列都没有
        assert int(attention[i].sum()) == prompt_len + response_len

        # 4. response 是右 padding 的：mask 是连续的一段
        assert mask[i, max_prompt : max_prompt + response_len].all()

    # 所有行的 response 都从同一列开始（左 padding 的直接后果）
    assert mask.shape[1] >= max_prompt


def test_sft_group_ids_are_per_row(tokenizer):
    dataset = fixture_sft_dataset()
    dataset.bind_tokenizer(tokenizer)
    batch = dataset.build_batch([0, 1, 2, 3])
    assert batch[F.GROUP_IDS].tolist() == [0, 1, 2, 3]
    assert batch.meta[F.NUM_GENERATIONS] == 1


def test_preference_group_ids_pair_rows(tokenizer):
    dataset = fixture_preference_dataset()
    dataset.bind_tokenizer(tokenizer)
    batch = dataset.build_batch([0, 1, 2])
    assert batch[F.GROUP_IDS].tolist() == [0, 0, 1, 1, 2, 2]
    assert batch.meta[F.NUM_GENERATIONS] == 2
    assert batch[F.PREFERENCE].tolist() == [1.0, -1.0, 1.0, -1.0, 1.0, -1.0]


def test_preference_sign_matches_the_chosen_text(tokenizer):
    """``+1`` 必须真的对应 chosen 那一行 —— 反了就训反了，而且不会报错。"""
    dataset = fixture_preference_dataset()
    dataset.bind_tokenizer(tokenizer)
    batch = dataset.build_batch([0])
    texts = batch.non_tensors[F.RESPONSE_TEXTS]
    signs = batch[F.PREFERENCE].tolist()
    for text, sign in zip(texts, signs):
        assert (sign > 0) == text.startswith("更好的回答")


# ======================================================================
# 取样游标
# ======================================================================
def test_cursor_advances_across_batches(tokenizer):
    """第二次取样不能从头开始 —— 重训同一批数据从曲线上看不出来。"""
    dataset = fixture_sft_dataset(shuffle=False)
    dataset.bind_tokenizer(tokenizer)
    first, cursor = dataset.next_batch_indices(0, 3)
    second, cursor = dataset.next_batch_indices(cursor, 3)
    assert first == [0, 1, 2]
    assert second == [3, 4, 5]
    assert cursor == 6


def test_indexing_wraps_but_the_cursor_does_not(tokenizer):
    """绕回发生在**取下标**时，游标本身单调递增。

    两者必须分开：如果游标也取模，「刚好走完一整圈」的存档会记成 0，
    与「从没训过」无法区分 —— 而那正是 resume 时最需要分辨的一刻。
    """
    dataset = fixture_sft_dataset(shuffle=False)
    dataset.bind_tokenizer(tokenizer)
    indices, cursor = dataset.next_batch_indices(len(dataset) - 1, 3)
    assert indices == [7, 0, 1]      # 下标绕回了开头
    assert cursor == len(dataset) + 2  # 游标继续数下去


def test_cursor_survives_a_whole_epoch(tokenizer):
    """走满一整圈之后 sampler_pos 不能变回 0。"""
    dataset = fixture_sft_dataset(shuffle=False, batch_size=4)
    dataset.bind_tokenizer(tokenizer)
    _, cursor = dataset.next_batch_indices(0, 4)
    _, cursor = dataset.next_batch_indices(cursor, 4)
    assert cursor == len(dataset)
    assert cursor != 0


def test_cursor_is_resumable_at_any_position(tokenizer):
    """从游标恢复拿到的数据，必须与「不中断」时完全一致。

    用「跑到末尾就重新 shuffle」那种写法，恢复之后顺序会变 —— 而 loss 曲线
    看不出差别，只有指标会略微不同，属于查不到底的那类偏差。
    """
    dataset = FixtureSFTDataset(shuffle=True, seed=7)
    dataset.bind_tokenizer(tokenizer)
    cursor = 0
    for _ in range(3):
        _, cursor = dataset.next_batch_indices(cursor, 2)
    expected, expected_next = dataset.next_batch_indices(cursor, 2)

    # 只恢复游标（等价于重建数据集 + 恢复 sampler_pos）
    resumed = FixtureSFTDataset(shuffle=True, seed=7)
    resumed.bind_tokenizer(tokenizer)
    got, got_next = resumed.next_batch_indices(cursor, 2)

    assert expected == got
    assert expected_next == got_next


def test_same_seed_gives_same_order(tokenizer):
    a = FixtureSFTDataset(shuffle=True, seed=11).order
    b = FixtureSFTDataset(shuffle=True, seed=11).order
    c = FixtureSFTDataset(shuffle=True, seed=12).order
    assert a == b
    assert a != c


def test_batch_larger_than_dataset_raises(tokenizer):
    dataset = fixture_sft_dataset()
    dataset.bind_tokenizer(tokenizer)
    with pytest.raises(ValueError, match="超过了数据集大小"):
        dataset.next_batch_indices(0, len(dataset) + 1)


# ======================================================================
# 按组切分
# ======================================================================
@pytest.fixture
def pair_batch(tokenizer):
    """4 个偏好对 = 8 行。组大小 2。"""
    dataset = fixture_preference_dataset()
    dataset.bind_tokenizer(tokenizer)
    batch = dataset.build_batch([0, 1, 2, 3])
    assert len(batch) == 8
    return batch


def test_split_by_group_keeps_pairs_together(pair_batch):
    """每个 mini-batch 里，每一对都必须**完整** —— 一正一负配齐。"""
    for chunk in pair_batch.split_by_group(4, shuffle=True, seed=0):
        assert len(chunk) % 2 == 0
        signs = chunk[F.PREFERENCE].reshape(-1, 2)
        # 每一对恰好一个 +1 一个 -1
        assert torch.equal(signs.sum(dim=1), torch.zeros(signs.shape[0]))
        assert torch.equal(signs.abs().sum(dim=1), torch.full((signs.shape[0],), 2.0))


def test_split_by_group_shuffles_groups_not_rows(pair_batch):
    """打乱的是组，不是行：组内的 chosen/rejected 顺序必须原样保留。

    如果实现成了按行打乱再拼回去，pattern 会变成 ``[+1,+1,-1,-1]`` ——
    而那正是「半个对被换到别的对里去了」的签名。
    """
    chunks = pair_batch.split_by_group(2, shuffle=True, seed=3)
    assert len(chunks) == 4
    for chunk in chunks:
        assert chunk[F.PREFERENCE].tolist() == [1.0, -1.0]
    pairs = [int(chunk[F.GROUP_IDS][0]) for chunk in chunks]
    assert sorted(pairs) == [0, 1, 2, 3]


def test_split_by_group_without_shuffle_matches_identity(pair_batch):
    """不 shuffle 时，每个 chunk 拿到的就是原来那几行（顺序原样）。"""
    chunks = pair_batch.split_by_group(4, shuffle=False)
    assert [chunk[F.PREFERENCE].tolist() for chunk in chunks] == [
        [1.0, -1.0] * 2,
        [1.0, -1.0] * 2,
    ]
    assert [chunk[F.GROUP_IDS].tolist() for chunk in chunks] == [
        [0, 0, 1, 1],
        [2, 2, 3, 3],
    ]


def test_split_by_group_rejects_partial_groups(pair_batch):
    """``size`` 不是组大小整数倍时报错，而不是静默丢掉半个对。"""
    with pytest.raises(ValueError, match="整数倍"):
        pair_batch.split_by_group(3)


def test_split_by_group_keeps_every_row_exactly_once(pair_batch):
    """切分是划分，不是采样 —— 丢行或多行都会让梯度统计悄悄偏掉。"""
    chunks = pair_batch.split_by_group(4, shuffle=True, seed=5)
    rows = torch.cat([chunk[F.PREFERENCE] for chunk in chunks])
    assert sorted(rows.tolist()) == [-1.0] * 4 + [1.0] * 4
    groups = torch.cat([chunk[F.GROUP_IDS] for chunk in chunks])
    assert sorted(groups.tolist()) == [0, 0, 1, 1, 2, 2, 3, 3]


def test_split_by_group_drops_last_when_asked(tokenizer):
    """6 行（3 对）、size=4：不 drop 时最后一块是 2 行（仍是一整个对）。"""
    dataset = fixture_preference_dataset()
    dataset.bind_tokenizer(tokenizer)
    batch = dataset.build_batch([0, 1, 2])
    assert len(batch) == 6

    kept = batch.split_by_group(4, shuffle=False)
    assert [len(c) for c in kept] == [4, 2]
    assert kept[-1][F.PREFERENCE].tolist() == [1.0, -1.0]

    dropped = batch.split_by_group(4, shuffle=False, drop_last=True)
    assert [len(c) for c in dropped] == [4]


def test_split_by_group_on_empty_batch():
    assert Batch(tensors={"x": torch.zeros(0, 3)}).split_by_group(2) == []


def test_split_by_group_single_row_group_size(tokenizer):
    """group_size=1 时与 split 同语义 —— SFT 走的就是这条。"""
    dataset = fixture_sft_dataset()
    dataset.bind_tokenizer(tokenizer)
    batch = dataset.build_batch([0, 1, 2, 3])
    chunks = batch.split_by_group(2, shuffle=False)
    assert [len(c) for c in chunks] == [2, 2]
