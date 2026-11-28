"""RL 的 prompt 来源：三层管道的 online 消费端。

RL 与离线家族不一样：它没有 ``dataset`` 组件，trainer 的 ``train_step`` 只吃
一个 prompt 列表。所以「数据集」在这里的形态是 **prompt 池 + 每步采样**，
而不是往 Batch 里塞张量。

加载全部委托给下两层，本文件不再有任何文件 IO 或格式判断：

    source = {"type": "hub", "repo": "OpenBMB/UltraFeedback", "field": "instruction"}
    pool = PromptPool(source, system_prompt=...)      # L1 load_rows + L2 归一 + 过滤
    sampler = PromptSampler(pool.items, per_step=8)   # 每步 8 条，跑完一轮自动洗牌

池子元素是 ``normalize_prompt_only`` 的产出（``{"messages": [...], "text": ...}``），
多轮 prompt 的 role 结构原样保留——引擎侧 ``chat_prompt_ids`` 认识 dict 记录，
不再走旧 ``_as_text`` 压扁的老路。纯 str 也被接受（旧行为兼容）。
"""

from __future__ import annotations

import random
from typing import Any

from data.data_utils import DropReport, _first_reason, make_filters, normalize_prompt_only
from data.sources import load_rows

__all__ = ["DATASET_ALIASES", "PromptPool", "PromptSampler"]

#: 内置别名。自定义数据集直接传 HF repo id 即可。
#: ``repo`` / ``modelscope`` 允许不同（多数镜像站与 HF 同名，但不保证）。
DATASET_ALIASES: dict[str, dict[str, str]] = {
    "ultrafeedback": {
        "repo": "OpenBMB/UltraFeedback",
        "modelscope": "OpenBMB/UltraFeedback",
        "field": "instruction",
        "split": "train",
    },
}


def hub_source(
    dataset: str,
    *,
    split: str | None = None,
    field: str | None = None,
    modelscope_id: str | None = None,
) -> dict[str, Any]:
    """把数据集名（内置别名或 HF repo id）解析成 hub source dict。"""
    alias = DATASET_ALIASES.get(dataset.lower())
    source: dict[str, Any] = {
        "type": "hub",
        "repo": alias["repo"] if alias else dataset,
        "split": split or (alias["split"] if alias else "train"),
    }
    resolved_field = field or (alias["field"] if alias else None)
    if resolved_field:
        source["field"] = resolved_field
    ms = modelscope_id or (alias["modelscope"] if alias else None)
    if ms:
        source["modelscope"] = ms
    return source


class PromptPool:
    """加载 + 归一 + 过滤后的 prompt 池（结构化记录）。"""

    def __init__(
        self,
        source: dict[str, Any],
        *,
        system_prompt: str | None = None,
        limit: int | None = None,
    ) -> None:
        if limit is not None and limit < 1:
            raise ValueError(f"limit 必须 >= 1，收到 {limit}")
        self.report = DropReport()
        filters = make_filters("prompt_only")
        self.items: list[dict[str, Any]] = []
        for row in load_rows(source):
            try:
                rec = normalize_prompt_only(row, system_prompt=system_prompt)
            except (TypeError, ValueError):
                self.report.drop("无法识别 prompt")
                continue
            reason = _first_reason(filters, rec)
            if reason:
                self.report.drop(reason)
            else:
                self.items.append(rec)
            if limit is not None and len(self.items) >= limit:
                break

        if not self.items:
            raise ValueError(
                f"{source} 里没有可用 prompt（共读入 "
                f"{len(self.items) + self.report.total} 行，"
                f"丢弃原因：{dict(self.report.counts)}）。"
            )

    def __len__(self) -> int:
        return len(self.items)

    def describe(self) -> str:
        dropped = f"，丢弃 {self.report.total} 条" if self.report.total else ""
        return f"prompt 池 {len(self.items)} 条{dropped}"


# ----------------------------------------------------------------------
# 每步采样
# ----------------------------------------------------------------------
class PromptSampler:
    """按 ``per_step`` 从 prompt 池里取一批，取完一轮自动洗牌重来。

    为什么需要它：``train_step(prompts)`` 会把**整个列表**一次送进 rollout。
    直接传 6 万条下载来的 prompt 等于一个 step 生成 48 万条序列 —— 必然 OOM。
    所以「数据集」与「每步 batch」必须是两个量。

    元素类型是透传的：``PromptPool.items``（dict 记录）或纯 str 列表都行，
    ``next()`` 原样返回 —— 格式判断不在这里做。
    """

    def __init__(
        self,
        prompts: list[Any],
        *,
        per_step: int | None = None,
        shuffle: bool = True,
        seed: int = 42,
    ) -> None:
        if not prompts:
            raise ValueError("prompt 池是空的")
        self.prompts = list(prompts)
        self.per_step = len(self.prompts) if per_step is None else int(per_step)
        if self.per_step < 1:
            raise ValueError(f"per_step 必须 >= 1，收到 {per_step}")
        self.shuffle = bool(shuffle)
        self._rng = random.Random(seed)
        self._order = list(range(len(self.prompts)))
        if self.shuffle:
            self._rng.shuffle(self._order)
        self._pos = 0

    def __len__(self) -> int:
        return len(self.prompts)

    def next(self) -> list[Any]:
        out: list[Any] = []
        while len(out) < self.per_step:
            if self._pos >= len(self._order):
                if self.shuffle:
                    self._rng.shuffle(self._order)
                self._pos = 0
            take = min(self.per_step - len(out), len(self._order) - self._pos)
            out.extend(
                self.prompts[index] for index in self._order[self._pos : self._pos + take]
            )
            self._pos += take
        return out

    def describe(self) -> str:
        return f"prompt 池 {len(self.prompts)} 条，每步采样 {self.per_step} 条"
