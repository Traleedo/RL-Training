from __future__ import annotations

import logging
from typing import Any, Sequence

import torch

from core import interfaces as F
from core.base_dataset import BaseDataset
from core.batch import Batch
from core.registry import register
from data.data_utils import (
    DropReport,
    _first_reason,
    _row_has,
    encode_normalized,
    is_conversational,
    make_filters,
    normalize_sft,
)
from data.sources import load_rows

__all__ = ["SFTDataset", "PreferenceDataset"]

logger = logging.getLogger(__name__)


def _pad_token_id(tokenizer: Any) -> int:
    pad = getattr(tokenizer, "pad_token_id", None)
    if pad is None:
        # 没有 pad token 的分词器（例如 GPT-2）经常用 eos 代替。这不是「随便挑
        # 一个凑数」：pad 位置在 attention_mask / response_mask 里都是 0，
        # 永远不会参与任何归约，所以它的取值只影响「读出来的数字好不好看」。
        pad = getattr(tokenizer, "eos_token_id", None)
    return int(pad if pad is not None else 0)


def _assistant_text(messages: Any) -> str:
    """从 conversational 的 chosen/rejected 消息列表取 assistant 原文。"""
    if not isinstance(messages, list):
        return ""
    return "\n".join(
        m.get("content", "")
        for m in messages
        if isinstance(m, dict) and m.get("role") == "assistant"
    )


class RowsDataset(BaseDataset):
    """共用骨架：source → 行 → 过滤 → 顺序。子类决定一条样本怎么编码。"""

    task: str

    def __init__(
        self,
        source: dict[str, Any] | None = None,
        *,
        path: str | None = None,
        prompt_field: str = "prompt",
        response_field: str = "response",
        chosen_field: str = "chosen",
        rejected_field: str = "rejected",
        system_prompt: str | None = None,
        max_prompt_tokens: int = 1024,
        max_response_tokens: int = 1024,
        min_response_tokens: int = 1,
        batch_size: int = 8,
        shuffle: bool = True,
        seed: int = 42,
        chat_template_kwargs: dict[str, Any] | None = None,
    ) -> None:
        super().__init__()
        if int(batch_size) < 1:
            raise ValueError(f"batch_size 必须 >= 1，收到 {batch_size}")
        self.batch_size = int(batch_size)
        self.fields = {
            "prompt": prompt_field,
            "response": response_field,
            "chosen": chosen_field,
            "rejected": rejected_field,
        }
        self.system_prompt = system_prompt
        self.max_prompt_tokens = int(max_prompt_tokens)
        self.max_response_tokens = int(max_response_tokens)
        self.min_response_tokens = int(min_response_tokens)
        self.chat_template_kwargs = dict(chat_template_kwargs or {})
        if source is None:
            if path is None:
                raise ValueError("要么给 source（dict），要么给 path（文件路径）")
            source = {"type": "file", "path": path}

        rows = load_rows(source)
        self.report = DropReport()
        filters = make_filters(self.task, fields=self.fields)
        self.records: list[dict[str, Any]] = []
        for row in rows:
            reason = _first_reason(filters, row)
            if reason:
                self.report.drop(reason)
            else:
                self.records.append(row)

        if not self.records:
            raise ValueError(
                f"{source} 里没有任何可用样本（共读入 {len(rows)} 行，"
                f"丢弃原因：{dict(self.report.counts)}）。"
            )
        if self.report.counts:
            logger.warning("数据集 %s 丢弃了样本：%s", source, dict(self.report.counts))
        self._init_order(shuffle=shuffle, seed=seed)

    # ------------------------------------------------------------------
    def __len__(self) -> int:
        return len(self.records)

    def metrics(self) -> dict[str, float]:
        return self.report.metrics()

    def _pad_id(self) -> int:
        return _pad_token_id(self._require_tokenizer())

    def _row_texts(self, row: dict[str, Any]) -> tuple[str, str]:
        """原始文本对，进 ``PROMPT_TEXTS`` / ``RESPONSE_TEXTS``。

        打分器（``reward.py``）拿它们重拼 ``[user, assistant]`` 对话，
        所以必须是**未渲染**的原文。conversational 多轮行取最后一条
        user 与全部 assistant 内容拼接 —— 多轮打分是有损的，v1 接受。
        """
        if is_conversational(row):
            if "messages" in row:
                msgs = list(row["messages"])
                split = next(
                    (i for i in range(len(msgs) - 1, -1, -1)
                     if msgs[i].get("role") == "assistant"), None)
                prompt_msgs = msgs[:split] if split is not None else msgs
                completion_msgs = [msgs[split]] if split is not None else []
            else:
                prompt_msgs = list(row.get("prompt") or [])
                completion_msgs = list(row.get("completion") or row.get("chosen") or [])
            user = [m.get("content", "") for m in prompt_msgs if m.get("role") == "user"]
            assistant = [
                m.get("content", "") for m in completion_msgs if m.get("role") == "assistant"
            ]
            return (user[-1] if user else "", "\n".join(assistant))
        prompt_text = str(_row_has(row, self.fields["prompt"]) or "")
        response_text = str(
            _row_has(row, self.fields["response"], "completion",
                     self.fields["chosen"], "chosen") or ""
        )
        return prompt_text, response_text

    def _too_long(self, *pieces: torch.Tensor) -> bool:
        if any(piece.numel() > self.max_response_tokens for piece in pieces):
            self.report.drop("response 过长")
            return True
        return False


@register("dataset", "sft")
class SFTDataset(RowsDataset):
    """``{prompt, response}`` / conversational / ``{messages}`` —— 监督微调。"""

    task = "sft"

    def build_batch(self, indices: Sequence[int]) -> Batch:
        tokenizer = self._require_tokenizer()
        prompt_ids, response_ids = [], []
        prompt_texts, response_texts = [], []
        for index in indices:
            row = self.records[index]
            try:
                norm = normalize_sft(
                    row, tokenizer, fields=self.fields,
                    system_prompt=self.system_prompt,
                    chat_template_kwargs=self.chat_template_kwargs,
                )
                enc = encode_normalized(norm, tokenizer)
            except (KeyError, ValueError):
                # 键组合/角色顺序不合法的行：计数丢弃而不是炸掉整个数据集
                self.report.drop("格式无法编码")
                continue
            p_ids, r_ids = enc["prompt_ids"], enc["completion_ids"]
            if p_ids.numel() == 0 or r_ids.numel() < self.min_response_tokens:
                self.report.drop("编码后过短")
                continue
            if p_ids.numel() > self.max_prompt_tokens:
                self.report.drop("prompt 过长")
                continue
            if self._too_long(r_ids):
                continue
            prompt_ids.append(p_ids)
            response_ids.append(r_ids)
            p_text, r_text = self._row_texts(row)
            prompt_texts.append(p_text)
            response_texts.append(r_text)

        if not prompt_ids:
            raise ValueError(
                f"这一批 {len(indices)} 个样本全部被过滤掉了"
                f"（累计丢弃原因：{dict(self.report.counts)}）。"
                f"把 max_*_tokens 调大，或换一批数据。"
            )

        return Batch.from_rollout(
            prompt_ids,
            response_ids,
            prompt_texts=prompt_texts,
            response_texts=response_texts,
            num_generations=1,
            pad_token_id=self._pad_id(),
        )


@register("dataset", "preference")
class PreferenceDataset(RowsDataset):
    """``{prompt, chosen, rejected}`` —— 偏好对比（DPO）。"""

    task = "preference"

    #: 对齐字段 + ``preference``（``+1`` chosen / ``-1`` rejected）。
    provides = frozenset(F.DATASET_OUTPUT_FIELDS | {F.PREFERENCE})

    @property
    def group_size(self) -> int:
        return 2

    def build_batch(self, indices: Sequence[int]) -> Batch:
        tokenizer = self._require_tokenizer()
        prompt_ids, response_ids = [], []
        prompt_texts, response_texts = [], []
        preferences: list[float] = []

        for index in indices:
            row = self.records[index]
            try:
                norm = normalize_sft(
                    row, tokenizer, fields=self.fields,
                    system_prompt=self.system_prompt,
                    chat_template_kwargs=self.chat_template_kwargs,
                )
                enc = encode_normalized(norm, tokenizer)
            except (KeyError, ValueError):
                self.report.drop("格式无法编码")
                continue
            p_ids = enc["prompt_ids"]
            c_ids, r_ids = enc["chosen_ids"], enc["rejected_ids"]
            if p_ids.numel() == 0 or min(c_ids.numel(), r_ids.numel()) < self.min_response_tokens:
                self.report.drop("编码后过短")
                continue
            if p_ids.numel() > self.max_prompt_tokens:
                self.report.drop("prompt 过长")
                continue
            if self._too_long(c_ids, r_ids):
                continue
            # 固定顺序：chosen 先、rejected 后。**但损失不依赖这个顺序** ——
            # F.PREFERENCE 才是它对内身份的权威来源（见 interfaces 里的说明）。
            prompt_ids.extend([p_ids, p_ids])
            response_ids.extend([c_ids, r_ids])
            p_text, _ = self._row_texts(row)
            if is_conversational(row):
                chosen_text = _assistant_text(row.get("chosen"))
                rejected_text = _assistant_text(row.get("rejected"))
            else:
                chosen_text = str(row.get(self.fields["chosen"]) or "")
                rejected_text = str(row.get(self.fields["rejected"]) or "")
            prompt_texts.extend([p_text, p_text])
            response_texts.extend([chosen_text, rejected_text])
            preferences.extend([1.0, -1.0])

        if not prompt_ids:
            raise ValueError(
                f"这一批 {len(indices)} 个偏好对全部被过滤掉了"
                f"（累计丢弃原因：{dict(self.report.counts)}）。"
            )

        batch = Batch.from_rollout(
            prompt_ids,
            response_ids,
            prompt_texts=prompt_texts,
            response_texts=response_texts,
            num_generations=2,
            pad_token_id=self._pad_id(),
        )
        batch[F.PREFERENCE] = torch.tensor(preferences, dtype=torch.float32)
        return batch
