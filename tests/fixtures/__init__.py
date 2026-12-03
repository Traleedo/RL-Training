"""测试夹具。

这里的假组件同时是「如何新增一个组件」的参考模板 —— 见
``src/components/losses/__init__.py`` 里 SOP 的说明。
"""

from __future__ import annotations

from tests.fixtures.configs import make_config
from tests.fixtures.tiny_lm import TinyCausalLM, encode_prompt
from tests.fixtures.tok import FakeTokenizer

# import 即注册（假组件用的都是 fixture_* 前缀，不会与真实组件冲突）
from tests.fixtures import components, datasets, models  # noqa: F401

__all__ = [
    "make_config",
    "TinyCausalLM",
    "encode_prompt",
    "FakeTokenizer",
    "components",
    "datasets",
    "models",
]
