"""TRL 数据格式接入：conversational 行、字段名兼容、token 边界修复。

背景：编码管线已对齐 TRL（``data.data_utils.maybe_apply_chat_template``），
prompt 与 completion 的边界由「整段渲染 − 字符级公共前缀」决定，completion
文本天然带 ``<|im_end|>`` 后缀。这里钉死三件事：

1. **eos 哨兵**（真实 Qwen3 tokenizer）：response 的最后一个 token 必须是
   ``<|im_end|>`` —— 旧实现（response 裸分词）永远学不到「什么时候停」，
   这条测试是那次静默 bug 的回归哨兵；
2. **两种表面格式**：standard（纯字符串字段）与 conversational（消息列表）
   产出同样的 Batch 契约；
3. **共享记录不可变**：``build_batch`` 绝不改数据行的原始 dict ——
   RECORDS 是类级共享的，改了它，后续批次会拿到被偷走字段的数据。
"""

from __future__ import annotations

import copy
import json
from typing import Any

import pytest
import torch

from core import interfaces as F
from data.datasets import PreferenceDataset, SFTDataset
from tests.fixtures.tok import FakeTokenizer


def write_jsonl(tmp_path, rows, name="data.jsonl"):
    path = tmp_path / name
    with path.open("w", encoding="utf-8") as handle:
        for row in rows:
            handle.write(json.dumps(row, ensure_ascii=False) + "\n")
    return path


@pytest.fixture
def tokenizer() -> FakeTokenizer:
    return FakeTokenizer(vocab_size=64)


# ======================================================================
# conversational 行
# ======================================================================
def test_conversational_sft_row_produces_a_valid_batch(tmp_path, tokenizer):
    """TRL 对话格式的 SFT 行走完全链路：response_mask 只盖 completion。"""
    path = write_jsonl(tmp_path, [{
        "prompt": [{"role": "user", "content": "甲"}],
        "completion": [{"role": "assistant", "content": "一"}],
    }])
    dataset = SFTDataset(source={"type": "file", "path": str(path)})
    dataset.bind_tokenizer(tokenizer)
    batch = dataset.build_batch([0])
    assert len(batch) == 1
    assert batch.non_tensors[F.RESPONSE_TEXTS] == ["一"]
    assert batch.non_tensors[F.PROMPT_TEXTS] == ["甲"]
    assert int(batch[F.RESPONSE_MASK][0].sum()) > 0


def test_conversational_preference_row_keeps_signs(tmp_path, tokenizer):
    """对话格式的偏好对：±1 与 chosen/rejected 文本必须对得上。"""
    path = write_jsonl(tmp_path, [{
        "prompt": [{"role": "user", "content": "甲"}],
        "chosen": [{"role": "assistant", "content": "更好的回答"}],
        "rejected": [{"role": "assistant", "content": "差的回答"}],
    }])
    dataset = PreferenceDataset(source={"type": "file", "path": str(path)})
    dataset.bind_tokenizer(tokenizer)
    batch = dataset.build_batch([0])
    assert len(batch) == 2
    assert batch[F.PREFERENCE].tolist() == [1.0, -1.0]
    # +1 那行必须是 chosen 的文本 —— 反了就训反了，而且不会报错
    assert batch.non_tensors[F.RESPONSE_TEXTS][0] == "更好的回答"
    assert batch.non_tensors[F.RESPONSE_TEXTS][1] == "差的回答"


def test_multiturn_messages_row_splits_the_last_assistant(tmp_path, tokenizer):
    """``{messages: [...]}`` 型（language modeling 形状）：最后一轮 assistant
    拆成 completion，之前的轮次进 prompt。"""
    path = write_jsonl(tmp_path, [{
        "messages": [
            {"role": "user", "content": "第一问"},
            {"role": "assistant", "content": "第一答"},
            {"role": "user", "content": "第二问"},
            {"role": "assistant", "content": "第二答"},
        ],
    }])
    dataset = SFTDataset(source={"type": "file", "path": str(path)})
    dataset.bind_tokenizer(tokenizer)
    batch = dataset.build_batch([0])
    assert len(batch) == 1
    # 监督目标只有最后一轮 assistant
    assert batch.non_tensors[F.RESPONSE_TEXTS] == ["第二答"]


def test_messages_row_without_assistant_is_dropped(tmp_path, tokenizer):
    path = write_jsonl(tmp_path, [
        {"messages": [{"role": "user", "content": "只有问题"}]},
        {"prompt": "甲", "response": "一"},
    ])
    dataset = SFTDataset(source={"type": "file", "path": str(path)})
    dataset.bind_tokenizer(tokenizer)
    # 丢弃发生在加载期（__init__ 的任务过滤链）：坏行被计数剔除，
    # 好行的下标紧缩到 [0] —— 编码期看到的永远都是通过过滤的行
    assert len(dataset) == 1
    batch = dataset.build_batch([0])
    assert len(batch) == 1
    assert dataset.metrics()["data/dropped/messages 里没有 assistant"] == 1


# ======================================================================
# 字段名兼容：TRL 命名（completion）与项目命名（response）等价
# ======================================================================
def test_trl_native_naming_works_directly(tmp_path, tokenizer):
    """TRL 的 ``{prompt, completion}`` 行不需要任何映射参数。"""
    path = write_jsonl(tmp_path, [{"prompt": "甲", "completion": "一"}])
    dataset = SFTDataset(source={"type": "file", "path": str(path)})
    dataset.bind_tokenizer(tokenizer)
    assert len(dataset) == 1
    batch = dataset.build_batch([0])
    assert batch.non_tensors[F.RESPONSE_TEXTS] == ["一"]


def test_field_mapping_still_works(tmp_path, tokenizer):
    """旧的字段映射参数（instruction/output）不受影响。"""
    path = write_jsonl(tmp_path, [{"instruction": "甲", "output": "一"}])
    dataset = SFTDataset(
        source={"type": "file", "path": str(path)},
        prompt_field="instruction", response_field="output",
    )
    dataset.bind_tokenizer(tokenizer)
    assert len(dataset.build_batch([0])) == 1


# ======================================================================
# chat_template_kwargs 透传
# ======================================================================
class _RecordingTokenizer(FakeTokenizer):
    """记录 apply_chat_template 收到的额外 kwargs，验证透传链路。"""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.seen_kwargs: list[dict[str, Any]] = []

    def apply_chat_template(self, messages, **kwargs):
        self.seen_kwargs.append({k: v for k, v in kwargs.items()
                                 if k not in ("add_generation_prompt", "tokenize")})
        return super().apply_chat_template(messages, **kwargs)


def test_chat_template_kwargs_are_forwarded(tmp_path):
    """``enable_thinking: false`` 这类模板参数要能从数据集配置传到模板。"""
    path = write_jsonl(tmp_path, [{"prompt": "甲", "response": "一"}])
    tokenizer = _RecordingTokenizer(vocab_size=64)
    dataset = SFTDataset(
        source={"type": "file", "path": str(path)},
        chat_template_kwargs={"enable_thinking": False},
    )
    dataset.bind_tokenizer(tokenizer)
    dataset.build_batch([0])
    assert tokenizer.seen_kwargs, "模板从未被调用"
    assert all(kw.get("enable_thinking") is False for kw in tokenizer.seen_kwargs)


# ======================================================================
# 共享记录不可变（测试顺序污染的回归哨兵）
# ======================================================================
def test_build_batch_never_mutates_rows(tmp_path, tokenizer):
    """``build_batch`` 之后，数据行的原始 dict 必须原样。

    RECORDS 是类级共享对象：任何一次就地修改（比如把 response pop 掉）
    都会让**之后**构造的数据集拿到被偷走字段的数据 —— 症状是「测试单独
    跑全过、整套跑挂一半」，或者更糟：真实训练里悄悄丢光所有样本。
    """
    rows = [{"prompt": "甲", "response": "一"}, {"prompt": "乙", "response": "二"}]
    path = write_jsonl(tmp_path, rows)
    dataset = SFTDataset(source={"type": "file", "path": str(path)})
    dataset.bind_tokenizer(tokenizer)
    snapshot = copy.deepcopy(dataset.records)
    dataset.build_batch([0])
    dataset.build_batch([1])
    assert dataset.records == snapshot


# ======================================================================
# 真实 tokenizer：eos 哨兵与边界等价（Qwen3-0.6B，离线）
# ======================================================================
def _load_qwen_tokenizer():
    import os

    os.environ.setdefault("HF_HUB_OFFLINE", "1")
    os.environ.setdefault("TRANSFORMERS_OFFLINE", "1")
    try:
        from transformers import AutoTokenizer

        return AutoTokenizer.from_pretrained("Qwen/Qwen3-0.6B", local_files_only=True)
    except Exception:  # noqa: BLE001 — 本地没有下载该 tokenizer 时跳过
        pytest.skip("本地没有 Qwen3-0.6B tokenizer，跳过真实分词器测试")


def test_sft_response_ends_with_im_end(tmp_path):
    """**eos 哨兵**：response 的最后一个 token 必须是 ``<|im_end|>``。

    旧实现里 response 裸分词、没有结尾标记 —— SFT 永远学不到「什么时候
    停」，推理时会一路生成到 max_new_tokens 才被截断，而且 loss 曲线
    完全正常。这是那条静默 bug 的回归哨兵。
    """
    tok = _load_qwen_tokenizer()
    path = write_jsonl(tmp_path, [{"prompt": "介绍一下强化学习", "response": "强化学习是机器学习的一个分支。"}])
    dataset = SFTDataset(source={"type": "file", "path": str(path)})
    dataset.bind_tokenizer(tok)
    batch = dataset.build_batch([0])

    im_end = tok.convert_tokens_to_ids("<|im_end|>")
    newline = tok("\n", add_special_tokens=False)["input_ids"][0]
    ids = batch.tensors[F.INPUT_IDS][0]
    mask = batch[F.RESPONSE_MASK][0].bool()
    assert mask.any(), "response_mask 为空 —— 边界切分失败了"
    tokens = ids[mask].tolist()
    assert im_end in tokens, (
        "response 段里没有 <|im_end|> —— 模型将学不到何时停止生成"
    )
    # <|im_end|> 之后最多只剩 chat 模板自带的一个换行（与 TRL 行为一致）
    assert tokens[-2:] == [im_end, newline] or tokens[-1] == im_end


def test_sft_boundary_matches_full_render(tmp_path):
    """分段分词拼接 == 整段渲染分词（Qwen3）。

    边界切分点在模板的 ``<|im_start|>assistant\\n`` 之后，特殊 token 是
    原子级的、换行是 BPE 干净边界，所以两侧独立分词再拼接必须与整段
    一次分词逐位一致 —— 不一致意味着 response_mask 盖错了 token。
    """
    tok = _load_qwen_tokenizer()
    path = write_jsonl(tmp_path, [{"prompt": "介绍一下强化学习", "response": "强化学习是机器学习的一个分支。"}])
    dataset = SFTDataset(source={"type": "file", "path": str(path)})
    dataset.bind_tokenizer(tok)
    batch = dataset.build_batch([0])

    ids = batch.tensors[F.INPUT_IDS][0]
    mask = batch[F.RESPONSE_MASK][0].bool()
    lengths = batch.non_tensors[F.PROMPT_LENGTHS]

    full = tok.apply_chat_template(
        [{"role": "user", "content": "介绍一下强化学习"},
         {"role": "assistant", "content": "强化学习是机器学习的一个分支。"}],
        tokenize=True,
    )
    prompt_len = int(lengths[0])
    tokens = ids.tolist()
    # 单行 batch 没有左 padding：前段是 prompt，后段是 response
    prompt_tokens = tokens[:prompt_len]
    response_tokens = tokens[prompt_len:]
    assert prompt_tokens + response_tokens == list(full), (
        "分段拼接与整段渲染不一致 —— response_mask 盖错了 token 位置"
    )
