from __future__ import annotations

import logging
import re
from collections import defaultdict
from types import SimpleNamespace

import torch

from core import interfaces as F
from core.base_scorer import Scorer
from core.batch import Batch
from core.registry import register

__all__ = ["RuledBasedMathReward"]

logger = logging.getLogger(__name__)
_MATH_VERIFY: SimpleNamespace | None = None


def _math_verify() -> SimpleNamespace:
    """首次使用时加载解析器，并构造两套 extraction config。

    - ``inner``：内容已从 ``<answer>`` 标签中定位，不再要求锚点；
    - ``anchored``：没有标签时的后备，只认 ``\\boxed{}`` / "answer is"。
    """
    global _MATH_VERIFY
    if _MATH_VERIFY is not None:
        return _MATH_VERIFY

    try:
        from latex2sympy2_extended import NormalizationConfig
        from math_verify import (
            ExprExtractionConfig,
            LatexExtractionConfig,
            parse,
            verify,
        )
    except ImportError as exc:  # pragma: no cover - 取决于环境
        raise ImportError(
            "RuledBasedMathReward 需要 math-verify 与 latex2sympy2-extended。"
            "安装：pip install 'math-verify>=0.9' 'latex2sympy2-extended>=1.11'"
        ) from exc

    normalization = NormalizationConfig(
        nits=False,
        malformed_operators=False,
        basic_latex=True,
        equations=True,
        boxed="all",  # 只能是 "all" / "last" / "none"；写 True 会静默失效
        units=True,
    )
    inner = [
        LatexExtractionConfig(
            normalization_config=normalization,
            boxed_match_priority=0,
            try_extract_without_anchor=True,
        ),
        ExprExtractionConfig(try_extract_without_anchor=True),
    ]
    anchored = [
        LatexExtractionConfig(
            normalization_config=normalization,
            boxed_match_priority=0,
            try_extract_without_anchor=False,
        ),
        ExprExtractionConfig(try_extract_without_anchor=False),
    ]
    _MATH_VERIFY = SimpleNamespace(
        parse=parse, verify=verify, inner=inner, anchored=anchored
    )
    return _MATH_VERIFY


_ANSWER_BLOCK = re.compile(
    r"<answer>\s*(?P<body>.*?)\s*</answer>", re.DOTALL | re.IGNORECASE
)
_FORMAT_PATTERN = re.compile(
    r"\A\s*<think>\s*\n.*?\n\s*</think>\s*\n\s*<answer>\s*\n.*?\n\s*</answer>\s*\Z",
    re.DOTALL,
)
_REASONING_PATTERN = re.compile(
    r"(?:^[ \t]*(?:\d+[.)]|[-*])[ \t]+"
    r"|\bStep[ \t]*\d+[ \t]*:"
    r"|\b(?:First|Second|Third|Next|Then|Finally)[ \t]*,)",
    re.IGNORECASE | re.MULTILINE,
)


@register("scorer", "ruled_based_math_reward")
class RuledBasedMathReward(Scorer):
    requires = frozenset({F.RESPONSE_TEXTS, F.RESPONSE_MASK, F.SOLUTIONS})

    def __init__(
        self,
        accuracy_weight: float = 0.4,
        reasoning_weight: float = 0.3,
        length_weight: float = 0.2,
        format_weight: float = 0.1,
        *,
        gate_auxiliary_on_correct: bool = True,
        reasoning_steps_for_full_credit: int = 3,
    ) -> None:
        super().__init__()
        weights = {
            "accuracy_weight": float(accuracy_weight),
            "reasoning_weight": float(reasoning_weight),
            "length_weight": float(length_weight),
            "format_weight": float(format_weight),
        }
        for name, value in weights.items():
            if value < 0:
                raise ValueError(f"{name} 必须 >= 0，收到 {value}")
            setattr(self, name, value)
        if sum(weights.values()) == 0:
            raise ValueError("四个权重不能全为 0，否则奖励恒为 0、训练毫无信号")
        if int(reasoning_steps_for_full_credit) < 1:
            raise ValueError(
                "reasoning_steps_for_full_credit 必须 >= 1，"
                f"收到 {reasoning_steps_for_full_credit}"
            )
        self.gate_auxiliary_on_correct = bool(gate_auxiliary_on_correct)
        self.reasoning_steps_for_full_credit = int(reasoning_steps_for_full_credit)
        self._last_metrics: dict[str, float] = {}

    def format_reward(self, response_texts: list[str]) -> list[float]:
        """严格匹配 ``<think>...</think>`` + ``<answer>...</answer>`` 的模板。"""
        return [
            1.0 if _FORMAT_PATTERN.fullmatch(text) is not None else 0.0
            for text in response_texts
        ]

    def reasoning_steps_reward(self, response_texts: list[str]) -> list[float]:

        full_credit = self.reasoning_steps_for_full_credit
        return [
            min(1.0, len(_REASONING_PATTERN.findall(text)) / full_credit)
            for text in response_texts
        ]

    # ------------------------------------------------------------------
    # 正确性：全批次只判定一次
    # ------------------------------------------------------------------
    def _correctness(
        self, response_texts: list[str], solutions: list[str]
    ) -> tuple[list[bool], dict[str, int]]:
        gold_cache: dict[str, list] = {}
        correct: list[bool] = []
        failed_gold = failed_answer = failed_verify = 0

        for response, solution in zip(response_texts, solutions):
            # GRPO 同一个 prompt 有 n 条采样，标准答案完全相同 —— 缓存掉重复解析
            if solution not in gold_cache:
                gold_cache[solution] = self._parse_gold(solution)
            gold = gold_cache[solution]
            if not gold:
                failed_gold += 1
                correct.append(False)
                continue

            answer = self._parse_answer(response)
            if not answer:
                failed_answer += 1
                correct.append(False)
                continue

            try:
                # math_verify.verify(gold, target)：顺序是「标准答案在前」。
                # 原实现两处顺序相反，同一个判定在 accuracy / length 里可能不同。
                correct.append(bool(_math_verify().verify(gold, answer)))
            except Exception:  # noqa: BLE001 — sympy/timeout 都可能，统一按答错
                failed_verify += 1
                logger.debug(
                    "verify 抛错，按答错处理：gold=%r answer=%r",
                    gold,
                    answer,
                    exc_info=True,
                )
                correct.append(False)

        if failed_verify:
            logger.warning(
                "%d/%d 条回答在 verify 时抛错，已按答错处理。",
                failed_verify,
                len(response_texts),
            )
        return correct, {"gold": failed_gold, "answer": failed_answer}

    @staticmethod
    def _parse_gold(solution: str) -> list:
        try:
            return _math_verify().parse(str(solution), extraction_mode="first_match")
        except Exception:  # noqa: BLE001
            logger.debug("标准答案解析失败：%r", str(solution)[:200], exc_info=True)
            return []

    @staticmethod
    def _parse_answer(response: str) -> list:
        """优先取最后一个 ``<answer>`` 标签里的内容，没有再退回锚点解析。"""
        blocks = list(_ANSWER_BLOCK.finditer(response))
        if blocks:
            candidate = blocks[-1].group("body")
            extraction = _math_verify().inner
        else:
            candidate = response
            extraction = _math_verify().anchored
        try:
            return _math_verify().parse(
                candidate,
                extraction_config=extraction,
                extraction_mode="first_match",
            )
        except Exception:  # noqa: BLE001
            logger.debug("回答解析失败：%r", response[-200:], exc_info=True)
            return []
    @staticmethod
    def _length_terms(
        lengths: list[int],
        correct: list[bool],
        group_ids: list[int] | None,
    ) -> list[float]:
        n = len(lengths)
        if n == 0:
            return []

        groups: dict[int, list[int]] = defaultdict(list)
        if group_ids is not None and len(group_ids) == n:
            for index, group_id in enumerate(group_ids):
                groups[int(group_id)].append(index)
        else:
            groups[0] = list(range(n))

        terms = [0.0] * n
        for members in groups.values():
            low = min(lengths[i] for i in members)
            high = max(lengths[i] for i in members)
            if high == low:
                continue
            span = high - low
            for i in members:
                lambda_val = 0.5 - (lengths[i] - low) / span
                terms[i] = lambda_val if correct[i] else min(0.0, lambda_val)
        return terms

    def score(self, batch: Batch) -> Batch:
        batch.require(
            F.RESPONSE_TEXTS, F.RESPONSE_MASK, F.SOLUTIONS,
            who=type(self).__name__,
        )
        response_texts = [str(text) for text in batch[F.RESPONSE_TEXTS]]
        solutions = [str(solution) for solution in batch[F.SOLUTIONS]]
        if len(solutions) != len(response_texts):
            # zip 会静默截断，然后奖励行数与 batch 对不上 —— 越早炸越好
            raise ValueError(
                f"{F.SOLUTIONS} 的长度 {len(solutions)} 与 "
                f"{F.RESPONSE_TEXTS} 的长度 {len(response_texts)} 不一致。"
                f"标准答案必须与 rollout 展开后的每一行逐行对齐。"
            )

        device = (
            batch[F.INPUT_IDS].device
            if F.INPUT_IDS in batch.tensors
            else torch.device("cpu")
        )

        if not response_texts:
            batch[F.REWARDS] = torch.zeros(0, dtype=torch.float32, device=device)
            self._last_metrics = {}
            return batch

        correct, parse_failures = self._correctness(response_texts, solutions)
        lengths = [int(length) for length in batch[F.RESPONSE_MASK].sum(dim=1).tolist()]
        if len(lengths) != len(response_texts):
            raise ValueError(
                f"{F.RESPONSE_MASK} 的行数 {len(lengths)} 与 "
                f"{F.RESPONSE_TEXTS} 的长度 {len(response_texts)} 不一致"
            )
        group_ids = (
            [int(gid) for gid in batch[F.GROUP_IDS].detach().to("cpu").tolist()]
            if F.GROUP_IDS in batch.tensors
            else None
        )

        reasoning = self.reasoning_steps_reward(response_texts)
        formats = self.format_reward(response_texts)
        length_terms = self._length_terms(lengths, correct, group_ids)

        total: list[float] = []
        for is_correct, reason, length_term, fmt in zip(
            correct, reasoning, length_terms, formats
        ):
            reward = (
                self.accuracy_weight * float(is_correct)
                + self.length_weight * length_term
            )
            if is_correct or not self.gate_auxiliary_on_correct:
                reward += (
                    self.reasoning_weight * reason
                    + self.format_weight * fmt
                )
            total.append(reward)

        batch[F.REWARDS] = torch.tensor(
            total, dtype=torch.float32, device=device
        )

        n = len(response_texts)
        self._last_metrics = {
            "reward/accuracy": sum(correct) / n,
            "reward/format": sum(formats) / n,
            "reward/reasoning": sum(reasoning) / n,
            "reward/length_term": sum(length_terms) / n,
            "reward/unparsed_gold": float(parse_failures["gold"]),
            "reward/unparsed_answer": float(parse_failures["answer"]),
        }
        if parse_failures["gold"]:
            logger.warning(
                "%d/%d 条标准答案解析失败（准确率项按 0 处理）。"
                "检查 %s 里是否混入了整段解题过程或非答案文本。",
                parse_failures["gold"], n, F.SOLUTIONS,
            )
        return batch

    def metrics(self) -> dict[str, float]:
        return dict(self._last_metrics)
