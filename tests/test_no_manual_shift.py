"""shift 只有一个出口。

背景
----
因果 LM 的 off-by-one：位置 ``i`` 的 token 由位置 ``i-1`` 的 logits 预测，
所以 HF 训练时是 ``logits[:, :-1]`` 对 ``labels[:, 1:]``。

这个 shift 只允许在 ``core/tensor_ops.gather_token_logprobs`` 里发生一次。
如果某个组件自己再切一刀，会出现「一个组件切了、另一个忘了」——
形状依然对得上（都是 ``[B, L-1, V]``），只是语义错位一位。
这类 bug 不会崩、不会 warning，只会让 KL 的各项差一点点、
让 ratio 的基准整体偏移，是最难查的一类。

所以这里做静态扫描：``models/`` 与 ``components/`` 里不许出现
「对 logits 丢掉最后一维」或「对 labels 丢掉第一位」的写法。
需要 logprob 就调 ``gather_token_logprobs``。

这个扫描曾经误报过两次，改动时请注意这两条边界
----------------------------------------------
1. **只扫代码，不扫文字。** 早先的版本只跳过以 ``#`` 开头的行，于是组件里
   用散文解释「不要写 ``logits[:, :-1]``」的文档字符串反而触发了告警 ——
   最需要写清楚这件事的地方，恰恰最不能写。现在用 ``tokenize`` 把字符串
   字面量覆盖的行整段跳过。

2. **只拦「token 对齐」的 shift，不拦所有序列维切片。** GAE 里有一句::

       next_values[:, :-1] = values[:, 1:]

   它把**价值**沿序列维右移一位，用来取 ``V(s_{t+1})``。这和「logits 与
   labels 错开一位以提取 logprob」是两件不相干的事：它不涉及词表维、不参与
   logprob 提取，也没有「一处切了另一处忘了」的隐患（它只在本文件内自洽）。
   早先的版本把它一并拦下，而误报的测试会被关掉 —— 那比不写测试更糟。

   所以规则改为「切片 + 名字」同时匹配：``[:, :-1]`` 要配上 ``logits``，
   ``[:, 1:]`` 要配上 ``labels`` / ``input_ids`` / ``targets``。
   代价是「变量名不叫 logits 的真 shift」会漏掉 —— 这是刻意接受的权衡。
"""

from __future__ import annotations

import io
import re
import tokenize
from pathlib import Path

import pytest

SRC = Path(__file__).resolve().parent.parent / "src"
SCANNED_DIRS = (SRC / "models", SRC / "components")

#: 砍掉序列最后一维，例如 ``logits[:, :-1]`` / ``logits[..., :-1, :]``
_DROP_LAST = re.compile(r"\[\s*(?::|\.\.\.)\s*,\s*:-1\s*(?:,|\])")

#: 砍掉序列第一维，例如 ``input_ids[:, 1:]`` / ``labels[..., 1:, :]``
_DROP_FIRST = re.compile(r"\[\s*(?::|\.\.\.)\s*,\s*1:\s*(?:,|\])")

#: 被 shift 的**对象**的名字。只有切片和名字同时命中才算违规 —— 见模块 docstring。
_LOGIT_LIKE = re.compile(r"\blogits\b")
_TOKEN_LIKE = re.compile(r"\b(?:labels|input_ids|targets)\b")


def scanned_files() -> list[Path]:
    return sorted(p for directory in SCANNED_DIRS for p in directory.rglob("*.py"))


def _string_covered_lines(text: str) -> set[int]:
    """被字符串字面量覆盖的行号集合。

    文档字符串和普通字符串里的示例代码不该被静态扫描 —— 否则「讲解这个坑」
    本身就会触发告警。
    """
    covered: set[int] = set()
    try:
        tokens = tokenize.generate_tokens(io.StringIO(text).readline)
        for tok in tokens:
            if tok.type == tokenize.STRING:
                covered.update(range(tok.start[0], tok.end[0] + 1))
    except (tokenize.TokenError, IndentationError):
        # 语法不完整的文件（例如正在编辑中）不该让守卫测试崩掉，
        # 退回「只跳过整行注释」的保守策略即可。
        return covered
    return covered


def find_manual_shifts(text: str) -> list[tuple[int, str]]:
    """返回 ``[(行号, 该行内容)]``，即所有手工 shift 的位置。"""
    skip = _string_covered_lines(text)
    hits: list[tuple[int, str]] = []
    for lineno, line in enumerate(text.splitlines(), start=1):
        if lineno in skip or line.strip().startswith("#"):
            continue
        logit_shift = _DROP_LAST.search(line) and _LOGIT_LIKE.search(line)
        token_shift = _DROP_FIRST.search(line) and _TOKEN_LIKE.search(line)
        if logit_shift or token_shift:
            hits.append((lineno, line.strip()))
    return hits


def test_scanned_directories_exist():
    assert scanned_files(), f"没扫到任何文件，本测试等于没跑：{SCANNED_DIRS}"


def test_the_scan_actually_catches_a_real_shift(tmp_path):
    """守卫测试自己也要被守卫。

    没有这一条，一个写坏的 regex 会让整个文件安静地空转通过 ——
    而「安静地通过」正是这个测试要防的那种失败模式。
    """
    bad = (
        "import torch\n"
        "def f(logits, input_ids):\n"
        "    lp = torch.log_softmax(logits[:, :-1, :], dim=-1)\n"
        "    lab = input_ids[:, 1:]\n"
        "    return lp, lab\n"
    )
    hits = find_manual_shifts(bad)
    assert len(hits) == 2, f"应当抓到两处 shift，实际抓到 {hits}"


def test_docstring_prose_is_not_scanned():
    """在文档里讲解这个坑，不能触发告警。"""
    prose = (
        '"""说明。\n\n'
        "不要写 ``logits[:, :-1]``，也不要写 ``input_ids[:, 1:]``。\n"
        '"""\n'
        "x = 1\n"
    )
    assert find_manual_shifts(prose) == []


def test_unrelated_sequence_shift_is_not_scanned():
    """GAE 的下一状态价值右移不是 token 对齐 shift，不该被拦。"""
    code = "next_values = torch.zeros_like(values)\nnext_values[:, :-1] = values[:, 1:]\n"
    assert find_manual_shifts(code) == []


@pytest.mark.parametrize("path", scanned_files(), ids=lambda p: str(p.name))
def test_no_manual_shift_in_component_or_model(path: Path):
    text = path.read_text(encoding="utf-8")
    hits = find_manual_shifts(text)
    if hits:
        rendered = "\n".join(f"  第 {n} 行：{line}" for n, line in hits)
        pytest.fail(
            f"{path.relative_to(SRC)} 出现了手工 shift：\n{rendered}\n"
            f"序列维的 off-by-one 只允许在 core/tensor_ops.gather_token_logprobs "
            f"里发生一次。请改调 gather_token_logprobs（或 Batch.token_logprobs），"
            f"否则会出现「一处切了、一处忘了」——形状对得上但语义错位一位，"
            f"不报错也查不出来。\n"
            f"如果这里切的是价值 / 注意力之类的非 token 对齐量，那属于本测试的"
            f"误报（见 tests/test_no_manual_shift.py 的模块 docstring，"
            f"它说明了规则边界），请调整本测试的匹配规则而不是删掉它。"
        )


def test_the_single_shift_authority_still_exists():
    """反向确认：拦截的前提是那个唯一出口还在。"""
    ops = SRC / "core" / "tensor_ops.py"
    text = ops.read_text(encoding="utf-8")
    assert "def gather_token_logprobs" in text, (
        "core/tensor_ops.py 里找不到 gather_token_logprobs —— "
        "全仓库唯一的 shift 出口没了，其余的守卫都失去意义。"
    )

    # 被扫描的两个目录里应当一处都没有（唯一出口在 core/，不在扫描范围内）
    hits = [
        f"{p.relative_to(SRC)}:{lineno}"
        for p in scanned_files()
        for lineno, _ in find_manual_shifts(p.read_text(encoding="utf-8"))
    ]
    assert hits == [], f"以下位置在手工 shift：{hits}"
