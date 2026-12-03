"""prompt 来源层测试（对应重写后的 L1+L2+L3 online 消费端）。

旧版测试针对 ``load_prompt_dataset``/``read_prompt_file``（已删除）。
新的契约分三层验证：

- ``hub_source``：别名 → source dict 的**纯函数**解析，不碰网络；
- ``PromptPool``：memory source 正门 + L2 归一 + 任务过滤链
  （多轮 role 结构不压扁是这次重写的核心动机，必须有回归守着）；
- ``data.sources.load_rows`` 的 hub fallback 与坏行 fail-fast。

下载部分用假的 ``datasets`` / ``modelscope`` 模块注入 ``sys.modules``：
这条路径要验的是**顺序与报错**（HF 失败 → ModelScope 兜底），不是真去联网。
"""

from __future__ import annotations

import sys
import types

import pytest

from data.data_utils import normalize_prompt_only
from data.prompts import DATASET_ALIASES, PromptPool, PromptSampler, hub_source
from data.sources import load_rows

# =====================================================================
# hub_source：别名解析（纯函数，无网络）
# =====================================================================


def test_alias_resolves_every_source_field():
    source = hub_source("UltraFeedback")
    assert source["repo"] == DATASET_ALIASES["ultrafeedback"]["repo"]
    assert source["split"] == "train"
    assert source["field"] == "instruction"
    assert source["modelscope"] == DATASET_ALIASES["ultrafeedback"]["modelscope"]


def test_alias_is_case_insensitive():
    assert hub_source("ULTRAFEEDBACK")["repo"] == DATASET_ALIASES["ultrafeedback"]["repo"]


def test_custom_repo_passes_through_without_field():
    source = hub_source("some-org/some-dataset")
    assert source == {"type": "hub", "repo": "some-org/some-dataset", "split": "train"}


def test_explicit_field_overrides_alias():
    assert hub_source("ultrafeedback", field="prompt")["field"] == "prompt"


# =====================================================================
# PromptPool：memory source 正门（L1+L2 汇合处）
# =====================================================================

MEMORY = {
    "type": "memory",
    "records": [
        "1+1等于几？",
        {"question": "天空为什么是蓝的？"},            # 唯一字符串键兜底
        {"prompt": [{"role": "user", "content": "第一轮"},
                    {"role": "assistant", "content": "回答"},
                    {"role": "user", "content": "追问"}]},  # 多轮：不许压扁
    ],
}


def test_str_rows_become_single_turn_user_records():
    pool = PromptPool({"type": "memory", "records": ["你好"]})
    rec = pool.items[0]
    assert rec["messages"] == [{"role": "user", "content": "你好"}]
    assert rec["text"] == "你好"


def test_single_string_key_row_is_accepted():
    pool = PromptPool({"type": "memory", "records": [{"question": "Q"}]})
    assert pool.items[0]["text"] == "Q"


def test_multi_turn_prompt_keeps_message_roles():
    """这次重写的核心动机：role 结构原样保留，绝不压扁成拼接字符串。"""
    pool = PromptPool(MEMORY)
    rec = pool.items[2]
    roles = [m["role"] for m in rec["messages"]]
    assert roles == ["user", "assistant", "user"]
    assert rec["text"] == "追问"        # text 取最后一轮，供非模板路径兜底


def test_system_prompt_is_injected_when_missing():
    pool = PromptPool({"type": "memory", "records": ["你好"]}, system_prompt="你是助手")
    assert pool.items[0]["messages"][0]["role"] == "system"


def test_blanks_and_duplicates_are_dropped_with_counts():
    pool = PromptPool({
        "type": "memory",
        "records": ["A", "  ", "A", "", {"question": "A"}],
    })
    assert len(pool) == 1
    assert dict(pool.report.counts) == {"prompt 为空": 2, "重复 prompt": 2}


def test_empty_pool_raises_with_drop_summary():
    with pytest.raises(ValueError, match="丢弃原因"):
        PromptPool({"type": "memory", "records": ["", "  "]})


def test_limit_stops_loading_early():
    pool = PromptPool({"type": "memory", "records": ["A", "B", "C"]}, limit=2)
    assert len(pool) == 2


def test_unrecognizable_row_is_counted_not_fatal():
    """两个字符串键的行不猜语义：计数丢弃，池子其余部分照常工作。"""
    pool = PromptPool({"type": "memory", "records": [{"a": "x", "b": "y"}, "OK"]})
    assert len(pool) == 1
    assert pool.report.counts["无法识别 prompt"] == 1


# =====================================================================
# PromptSampler：每步采样，返回结构化记录
# =====================================================================


def test_sampler_returns_structured_records_and_respects_per_step():
    pool = PromptPool(MEMORY)
    sampler = PromptSampler(pool.items, per_step=2, shuffle=False, seed=7)
    batch = sampler.next()
    assert len(batch) == 2
    assert all(isinstance(item, dict) and "messages" in item for item in batch)


def test_sampler_passes_plain_strings_through():
    """旧行为兼容：str 池子原样返回，格式判断不进采样器。"""
    sampler = PromptSampler(["a", "b"], per_step=2, shuffle=False)
    assert sampler.next() == ["a", "b"]


def test_sampler_rejects_per_step_below_one():
    with pytest.raises(ValueError, match="per_step"):
        PromptSampler(["a"], per_step=0)


# =====================================================================
# sources.load_rows：hub fallback 与坏行 fail-fast
# =====================================================================


def test_hub_falls_back_to_modelscope_when_hf_fails(monkeypatch):
    """HF 失败 → ModelScope 兜底，顺序固定；field 做列裁剪。"""
    calls: list[str] = []

    def fake_hf_load(repo, split=None):
        calls.append("hf")
        raise RuntimeError("网络不通")

    def fake_ms_load(name, split=None, **kwargs):
        assert kwargs.get("trust_remote_code") is True   # 脚本性镜像必须显式声明
        calls.append("ms")
        return [{"instruction": "x"}]

    datasets_stub = types.ModuleType("datasets")
    datasets_stub.load_dataset = fake_hf_load

    ms_root = types.ModuleType("modelscope")
    ms_ds = types.ModuleType("modelscope.msdatasets")
    ms_ds.MsDataset = types.SimpleNamespace(load=staticmethod(fake_ms_load))
    ms_root.msdatasets = ms_ds

    monkeypatch.setitem(sys.modules, "datasets", datasets_stub)
    monkeypatch.setitem(sys.modules, "modelscope", ms_root)
    monkeypatch.setitem(sys.modules, "modelscope.msdatasets", ms_ds)

    rows = load_rows({"type": "hub", "repo": "some/repo", "field": "instruction"})
    assert rows == [{"instruction": "x"}]
    assert calls == ["hf", "ms"]          # 先 HF 后 ModelScope，顺序固定


def test_bad_jsonl_line_raises_with_lineno(tmp_path):
    path = tmp_path / "bad.jsonl"
    path.write_text('{"prompt": "甲"}\n这不是JSON\n', encoding="utf-8")
    with pytest.raises(ValueError, match=":2"):    # 报错必须带行号
        load_rows({"type": "file", "path": str(path)})


def test_json_array_file_is_detected_by_content(tmp_path):
    """内容探测不看扩展名：.jsonl 扩展名装 JSON 数组也能读对。"""
    path = tmp_path / "array.jsonl"
    path.write_text('[{"prompt": "甲"}, {"prompt": "乙"}]', encoding="utf-8")
    assert len(load_rows({"type": "file", "path": str(path)})) == 2


def test_normalize_prompt_only_rejects_two_string_keys():
    """恰有两个字符串键 → 宁可报错也不猜。"""
    with pytest.raises(ValueError, match="无法识别"):
        normalize_prompt_only({"a": "x", "b": "y"})
