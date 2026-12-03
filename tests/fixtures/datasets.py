"""夹具数据集 —— 数据在内存里，不走文件。

``registry`` 侧注册成 ``fixture_*``，与 ``configs/`` 里 actor / rollout 引用
``tests/fixtures/`` 是同一套惯例：真实使用把 ``type`` 换成 ``sft`` /
``preference`` 即可，算法配置一个字都不用改。

**为什么在内存里**：三层管道的 L1 有 ``memory`` 来源，夹具数据从正门
（``{"type": "memory", ...}``）注入，与文件路径走完全相同的 L2/L3 管线
（归一、过滤、计数、编码）——不再覆写 ``_load`` 打洞。
"""

from __future__ import annotations

from typing import Any

from data.datasets import PreferenceDataset, SFTDataset
from core.registry import register

__all__ = [
    "DEMO_SFT",
    "DEMO_PREFERENCE",
    "FixtureSFTDataset",
    "FixturePreferenceDataset",
    "fixture_sft_dataset",
    "fixture_preference_dataset",
]

#: 8 条，足够切出多个 mini-batch
DEMO_SFT: list[dict[str, Any]] = [
    {"prompt": f"问题 {i}：解释一下这个现象。", "response": f"答案 {i}：因为它符合规律。"}
    for i in range(8)
]

#: 6 对，全部合法（Δ≠0、无空值）—— 过滤行为由 test_dataset.py 用坏行覆盖。
DEMO_PREFERENCE: list[dict[str, Any]] = [
    {"prompt": f"提示 {i}", "chosen": f"更好的回答 {i}，更长更完整。",
     "rejected": f"差的回答 {i}"}
    for i in range(6)
]


@register("dataset", "fixture_jsonl_sft")
class FixtureSFTDataset(SFTDataset):
    def __init__(self, records: list[dict[str, Any]] | None = None, **overrides: Any) -> None:
        overrides.setdefault("source", {"type": "memory", "records": records or DEMO_SFT})
        super().__init__(**overrides)


@register("dataset", "fixture_jsonl_preference")
class FixturePreferenceDataset(PreferenceDataset):
    def __init__(self, records: list[dict[str, Any]] | None = None, **overrides: Any) -> None:
        overrides.setdefault(
            "source", {"type": "memory", "records": records or DEMO_PREFERENCE}
        )
        super().__init__(**overrides)


def fixture_sft_dataset(**overrides: Any) -> FixtureSFTDataset:
    """直接构造一个夹具数据集（不需要 YAML）。"""
    return FixtureSFTDataset(**overrides)


def fixture_preference_dataset(**overrides: Any) -> FixturePreferenceDataset:
    return FixturePreferenceDataset(**overrides)
