"""数学规则奖励的契约与逻辑测试。

真正的 sympy 判定交给 ``math_verify``（它内部用子进程做超时，在部分环境里
不可用），所以这里 monkeypatch 掉解析与 verify，只验证本模块自己的逻辑：
奖励对齐、符号约定、张量类型、组内长度归一化、格式锚定。
"""

from __future__ import annotations

from types import SimpleNamespace

import pytest
import torch

from core import interfaces as F
from core.batch import Batch
from core.registry import is_registered

from components.scorers import ruled_based_math_reward as mod
from components.scorers.ruled_based_math_reward import RuledBasedMathReward

VALID = "<think>\nStep 1: think\nStep 2: more\n</think>\n<answer>\n42\n</answer>"


def make_batch(
    responses: list[str],
    solutions: list[str],
    lengths: list[int],
    groups: list[int] | None = None,
) -> Batch:
    """构造一个最小 Batch：response_mask 的行和就是 token 长度。"""
    rows, width = len(responses), max(lengths)
    mask = torch.zeros((rows, width), dtype=torch.long)
    for index, length in enumerate(lengths):
        mask[index, :length] = 1
    tensors: dict[str, torch.Tensor] = {F.RESPONSE_MASK: mask}
    if groups is not None:
        tensors[F.GROUP_IDS] = torch.tensor(groups, dtype=torch.long)
    return Batch(
        tensors=tensors,
        non_tensors={
            F.RESPONSE_TEXTS: list(responses),
            F.SOLUTIONS: list(solutions),
        },
    )


def test_registered_under_expected_name():
    """「import 就是注册」：没有这一条，YAML 里引用时会报未注册。"""
    assert is_registered("scorer", "ruled_based_math_reward")


# ---------------------------------------------------------------------
# 纯文本分项
# ---------------------------------------------------------------------
def test_format_anchors_whole_text_not_any_line():
    scorer = RuledBasedMathReward()
    assert scorer.format_reward([VALID]) == [1.0]

    # 旧实现的 re.MULTILINE 会让 ^/$ 匹配任意行首尾，于是这一段会被误判为 1
    assert scorer.format_reward(["前言\n" + VALID]) == [0.0]
    # 缺少 think 段
    assert scorer.format_reward(["<answer>\n42\n</answer>"]) == [0.0]
    # 标签后没有换行
    assert scorer.format_reward(["<think>x</think>\n<answer>\n42\n</answer>"]) == [0.0]


def test_reasoning_counts_numbered_lines_anywhere():
    scorer = RuledBasedMathReward()
    # 旧实现的 ^\d+\. 没有 MULTILINE，只能匹配整段开头，这里会得到 0
    assert scorer.reasoning_steps_reward(["intro\n1. a\n2. b\n3. c"]) == [1.0]
    assert scorer.reasoning_steps_reward(["Step 1: a\nStep 2: b\nStep 3: c"]) == [1.0]
    assert scorer.reasoning_steps_reward(["no steps at all"]) == [0.0]


# ---------------------------------------------------------------------
# 输出契约
# ---------------------------------------------------------------------
def test_score_writes_aligned_float_tensor(monkeypatch):
    scorer = RuledBasedMathReward()
    monkeypatch.setattr(
        scorer,
        "_correctness",
        lambda responses, solutions: ([True, False, True], {"gold": 0, "answer": 0}),
    )
    batch = make_batch(["a", "b", "c"], ["1", "2", "3"], lengths=[10, 20, 30])

    rewards = scorer.score(batch)[F.REWARDS]

    # 必须是张量：下游 processor 直接 .mean()/.std()，写 list 会在那里 AttributeError
    assert isinstance(rewards, torch.Tensor)
    assert rewards.shape == (3,)
    assert rewards.dtype == torch.float32


def test_score_rejects_solution_length_mismatch():
    batch = make_batch(["a", "b"], ["1", "2"], lengths=[1, 2])
    # 绕开 Batch 的不变量检查，模拟调用方传错长度
    batch.non_tensors[F.SOLUTIONS] = ["1"]

    with pytest.raises(ValueError, match="逐行对齐"):
        RuledBasedMathReward().score(batch)


def test_missing_solutions_fails_fast():
    batch = Batch(
        tensors={F.RESPONSE_MASK: torch.ones((1, 3), dtype=torch.long)},
        non_tensors={F.RESPONSE_TEXTS: ["x"]},
    )
    with pytest.raises(KeyError, match=F.SOLUTIONS):
        RuledBasedMathReward().score(batch)


# ---------------------------------------------------------------------
# 正确性与符号
# ---------------------------------------------------------------------
def test_unparseable_gold_does_not_truncate_rewards(monkeypatch):
    """旧的 accuracy_reward 在 ``continue`` 前忘了 append，列表会短一行。"""
    scorer = RuledBasedMathReward()
    monkeypatch.setattr(
        RuledBasedMathReward,
        "_parse_gold",
        staticmethod(lambda solution: [] if solution == "bad" else ["gold"]),
    )
    monkeypatch.setattr(
        RuledBasedMathReward, "_parse_answer", staticmethod(lambda response: ["answer"])
    )
    monkeypatch.setattr(
        mod, "_math_verify", lambda: SimpleNamespace(verify=lambda gold, answer: True)
    )

    correct, failures = scorer._correctness(["r1", "r2"], ["bad", "good"])

    assert correct == [False, True]  # 逐行对齐，没有因为跳过而错位
    assert failures == {"gold": 1, "answer": 0}


def test_wrong_answer_never_outscores_correct_answer(monkeypatch):
    scorer = RuledBasedMathReward()
    monkeypatch.setattr(
        scorer,
        "_correctness",
        lambda responses, solutions: ([False, True], {"gold": 0, "answer": 0}),
    )
    # 等长 -> 长度项为 0，排除长度项的干扰
    batch = make_batch([VALID, VALID], ["x", "y"], lengths=[50, 50])

    rewards = scorer.score(batch)[F.REWARDS]

    assert rewards[0].item() == pytest.approx(0.0)  # 答错：辅助项全部被 gate 掉
    assert rewards[1].item() > rewards[0].item()


def test_metrics_are_reported(monkeypatch):
    scorer = RuledBasedMathReward()
    monkeypatch.setattr(
        scorer,
        "_correctness",
        lambda responses, solutions: ([True, False], {"gold": 0, "answer": 1}),
    )
    scorer.score(make_batch([VALID, VALID], ["1", "2"], lengths=[10, 10]))
    metrics = scorer.metrics()
    assert metrics["reward/accuracy"] == pytest.approx(0.5)
    assert metrics["reward/format"] == pytest.approx(1.0)
    assert metrics["reward/unparsed_answer"] == pytest.approx(1.0)


# ---------------------------------------------------------------------
# 长度项
# ---------------------------------------------------------------------
def test_length_term_is_group_relative(monkeypatch):
    """同一组的 10/10 等长 -> 0；另一组的 10/20 -> +0.5 / -0.5。

    整批归一化的旧实现会把第一组的两条也算成 +0.5，跨题比较长度没有意义。
    """
    scorer = RuledBasedMathReward(
        accuracy_weight=0.0,
        reasoning_weight=0.0,
        length_weight=1.0,
        format_weight=0.0,
    )
    monkeypatch.setattr(
        scorer,
        "_correctness",
        lambda responses, solutions: ([True] * 4, {"gold": 0, "answer": 0}),
    )
    batch = make_batch(
        ["a"] * 4, ["1"] * 4, lengths=[10, 10, 10, 20], groups=[0, 0, 1, 1]
    )

    terms = scorer.score(batch)[F.REWARDS].tolist()

    assert terms[0] == pytest.approx(0.0)
    assert terms[1] == pytest.approx(0.0)
    assert terms[2] == pytest.approx(0.5)
    assert terms[3] == pytest.approx(-0.5)


def test_length_term_never_rewards_wrong_answers():
    terms = RuledBasedMathReward._length_terms(
        lengths=[10, 20], correct=[False, False], group_ids=[0, 0]
    )
    # 最短的错答拿 0（不是 +0.5），最长的错答拿 -0.5
    assert terms == [pytest.approx(0.0), pytest.approx(-0.5)]
