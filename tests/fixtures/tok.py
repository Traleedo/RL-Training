"""假分词器 —— 模仿 HF tokenizer 的那三个接口。

为什么值得单独写一个假的
------------------------
数据集只用到真实分词器的三样东西：``apply_chat_template``、``__call__``、
``pad_token_id``。把它们假的实现出来，就能在不下载任何模型的前提下把
「读数据 → 分词 → 对齐 → 成 Batch」整条链路跑通，而且**确定性**：

- 同一个字符串永远编码成同一串 id（sha256，不用内置 ``hash()`` ——
  后者有进程级随机盐，跨进程不稳定）；
- 不同字符串一定不同（tests/test_dataset.py 会断言 chosen 与 rejected
  编码后不相等，否则「偏好对」这件事本身就是假的）。

这不是「为了跑得快而近似」，而是与 ``fixture_tiny`` 模型同一种做法：
算法与数据只看得见 id 序列和 Batch，看不见分词器是谁。
"""

from __future__ import annotations

import hashlib
from typing import Any, Sequence

__all__ = ["FakeTokenizer"]


class FakeTokenizer:
    """确定性假分词器。每个字符编码成一个 token。"""

    def __init__(
        self,
        vocab_size: int = 64,
        *,
        pad_token_id: int = 0,
        eos_token_id: int = 1,
        chat_template_marker: str = "chatml",
    ) -> None:
        self.vocab_size = int(vocab_size)
        self.pad_token_id = int(pad_token_id)
        self.eos_token_id = int(eos_token_id)
        #: 换一个值就等价于换一套对话模板 —— 用于测试「模板不一致会导致什么」
        self.chat_template_marker = chat_template_marker

    # ------------------------------------------------------------------
    def apply_chat_template(
        self,
        messages: Sequence[dict[str, str]],
        *,
        add_generation_prompt: bool = False,  # 与 HF 一致：默认不追加生成引导
        tokenize: bool = True,
        **kwargs: Any,
    ) -> list[int]:
        rendered = self.render(messages, add_generation_prompt=add_generation_prompt)
        if not tokenize:
            return rendered  # type: ignore[return-value]
        return self.encode(rendered)

    def __call__(
        self, text: str, *, add_special_tokens: bool = True, **kwargs: Any
    ) -> dict[str, list[int]]:
        return {"input_ids": self.encode(text)}

    # ------------------------------------------------------------------
    def render(
        self, messages: Sequence[dict[str, str]], *, add_generation_prompt: bool
    ) -> str:
        parts = [f"<|{m['role']}|>{m['content']}" for m in messages]
        if add_generation_prompt:
            parts.append("<|assistant|>")
        return f"<|{self.chat_template_marker}|>" + "".join(parts)

    def encode(self, text: str) -> list[int]:
        """确定性编码：长度 = 字符数，取值由 sha256 决定。"""
        if not text:
            return []
        digest = hashlib.sha256(text.encode("utf-8")).digest()
        return [digest[(i * 3) % len(digest)] % self.vocab_size for i in range(len(text))]
