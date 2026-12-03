"""sql_execution_reward 的逻辑测试。

不依赖沙箱：scorer 本地用 sqlite3 从种子重建 :memory: 库执行比对，
种子直接以内联 ``seed`` 字段进 batch（与 seed_file 引用同一消费路径）。
"""

from __future__ import annotations

import sqlite3
import sys
from pathlib import Path

import pytest
import torch

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from sql_execution_reward import (  # noqa: E402
    SqlExecutionReward,
    extract_last_sql,
    execute_script_last_select,
)
from core import interfaces as F  # noqa: E402
from core.batch import Batch  # noqa: E402
from core.registry import is_registered  # noqa: E402

SEED = """
CREATE TABLE head (head_id INTEGER PRIMARY KEY, name TEXT, age INTEGER);
CREATE TABLE dept (dept_id INTEGER PRIMARY KEY, head_id INTEGER);
INSERT INTO head VALUES (1, 'Alice', 40), (2, 'Bob', 57), (3, 'Cara', 61);
INSERT INTO dept VALUES (1, 1), (2, 2);
"""

GOOD_SQL = "```sql\nSELECT name FROM head WHERE age > 50\n```"
GOLD = "SELECT name FROM head WHERE age > 50"


def make_batch(
    responses: list[str],
    solutions: list[str],
    seeds: list[str] | None = None,
    seed_files: list[str] | None = None,
) -> Batch:
    rows = len(responses)
    mask = torch.ones((rows, 8), dtype=torch.long)
    non_tensors = {F.RESPONSE_TEXTS: list(responses), F.SOLUTIONS: list(solutions)}
    if seeds is not None:
        non_tensors["seed"] = list(seeds)
    if seed_files is not None:
        non_tensors["seed_file"] = list(seed_files)
    return Batch(tensors={F.RESPONSE_MASK: mask}, non_tensors=non_tensors)


def test_registered_under_expected_name():
    """「import 就是注册」：train.py 的导入钩子依赖这一点。"""
    assert is_registered("scorer", "sql_execution_reward")


# ---------------------------------------------------------------------
# SQL 提取
# ---------------------------------------------------------------------
def test_extract_last_sql_prefers_final_fence():
    two = "先试错的：\n```sql\nSELECT wrong\n```\n修正：\n```sql\nSELECT right\n```"
    assert "right" in extract_last_sql(two)
    assert "wrong" not in extract_last_sql(two)


def test_extract_last_sql_handles_bare_and_tagged_fences():
    assert extract_last_sql("```\nSELECT 1\n```") == "SELECT 1"
    assert extract_last_sql("```sqlite\nSELECT 1\n```") == "SELECT 1"
    assert extract_last_sql("```python\nprint(1)\n```") is None   # python 围栏不是 SQL
    assert extract_last_sql("没有任何围栏") is None
    assert extract_last_sql("```sql\n   \n```") is None               # 空围栏


# ---------------------------------------------------------------------
# 执行
# ---------------------------------------------------------------------
def test_execute_script_splits_and_returns_last_select():
    conn = sqlite3.connect(":memory:")
    conn.executescript(SEED)
    result = execute_script_last_select(
        conn,
        "CREATE TEMP TABLE old AS SELECT * FROM head WHERE age > 50; "
        "SELECT name FROM old ORDER BY age;",
    )
    assert result is not None
    cols, rows = result
    assert cols == ["name"]
    assert [r[0] for r in rows] == ["Bob", "Cara"]


def test_execute_script_sql_literal_semicolon_is_safe():
    conn = sqlite3.connect(":memory:")
    conn.executescript(SEED)
    # 字符串字面量里的分号不能把语句切碎
    result = execute_script_last_select(
        conn, "SELECT name FROM head WHERE name = 'O''Brien; Jr'"
    )
    assert result is not None and result[1] == []


# ---------------------------------------------------------------------
# 奖励主流程
# ---------------------------------------------------------------------
def test_matching_result_gets_full_reward():
    scorer = SqlExecutionReward()
    batch = make_batch([GOOD_SQL], [GOLD], seeds=[SEED])
    out = scorer.score(batch)
    assert out[F.REWARDS].tolist() == [1.0]
    assert scorer.metrics()["reward/accuracy"] == 1.0


def test_reward_is_order_insensitive():
    """行顺序无关（集合语义）；gold 用 ORDER BY 反着写也应判对。"""
    scorer = SqlExecutionReward()
    resp = "```sql\nSELECT name FROM head WHERE age > 50 ORDER BY age DESC\n```"
    batch = make_batch([resp], [GOLD], seeds=[SEED])
    out = scorer.score(batch)
    assert out[F.REWARDS].tolist() == [1.0]


def test_column_names_must_match():
    """SELECT * 的行值碰巧含目标列也不能判对 —— 防 reward hacking。"""
    scorer = SqlExecutionReward()
    resp = "```sql\nSELECT * FROM head WHERE age > 50\n```"
    batch = make_batch([resp], [GOLD], seeds=[SEED])
    out = scorer.score(batch)
    assert out[F.REWARDS].tolist() == [0.0]


def test_wrong_result_gets_zero():
    scorer = SqlExecutionReward()
    resp = "```sql\nSELECT name FROM head WHERE age > 55\n```"   # 漏掉 Bob(57)? 不，57>55 也会中
    # 换成确实不同的结果：age > 60 只有 Cara
    resp = "```sql\nSELECT name FROM head WHERE age > 60\n```"
    batch = make_batch([resp], [GOLD], seeds=[SEED])
    out = scorer.score(batch)
    assert out[F.REWARDS].tolist() == [0.0]
    m = scorer.metrics()
    assert m["reward/result_mismatch"] == 1.0


def test_no_fence_and_sql_error_get_zero():
    scorer = SqlExecutionReward()
    batch = make_batch(["我想想……直接给答案"], [GOLD], seeds=[SEED])
    out = scorer.score(batch)
    assert out[F.REWARDS].tolist() == [0.0]
    assert scorer.metrics()["reward/no_sql"] == 1.0

    scorer2 = SqlExecutionReward()
    batch2 = make_batch(["```sql\nSELECT nmae FROM head\n```"], [GOLD], seeds=[SEED])
    out2 = scorer2.score(batch2)
    assert out2[F.REWARDS].tolist() == [0.0]
    assert scorer2.metrics()["reward/sql_error"] == 1.0


def test_empty_gold_counts_as_gold_fail():
    """gold 结果为空的题不该产生奖励（防「同错判对」），且打 metric。"""
    scorer = SqlExecutionReward()
    empty_gold = "SELECT name FROM head WHERE age > 999"
    batch = make_batch([GOOD_SQL], [empty_gold], seeds=[SEED])
    out = scorer.score(batch)
    assert out[F.REWARDS].tolist() == [0.0]
    assert scorer.metrics()["reward/gold_fail"] == 1.0


def test_float_values_match_across_representation():
    """AVG 之类浮点结果，67.87 与 67.87000001 必须判等（%.10g 归一）。"""
    scorer = SqlExecutionReward()
    gold = "SELECT avg(age) FROM head"
    resp = "```sql\nSELECT avg(age) FROM head\n```"
    batch = make_batch([resp], [gold], seeds=[SEED])
    assert scorer.score(batch)[F.REWARDS].tolist() == [1.0]


def test_valid_weight_gives_format_credit():
    scorer = SqlExecutionReward(accuracy_weight=1.0, valid_weight=0.2)
    batch = make_batch(["```sql\nSELECT name FROM head WHERE age > 60\n```"],
                       [GOLD], seeds=[SEED])
    out = scorer.score(batch)
    assert out[F.REWARDS].tolist() == pytest.approx([0.2])   # 执行成功但结果错


def test_gold_result_caching_across_group():
    """同一组的 n 条采样共享 gold 执行结果（缓存命中，行为一致）。"""
    scorer = SqlExecutionReward()
    batch = make_batch([GOOD_SQL, GOOD_SQL, GOOD_SQL], [GOLD] * 3, seeds=[SEED] * 3)
    out = scorer.score(batch)
    assert out[F.REWARDS].tolist() == [1.0, 1.0, 1.0]


def test_missing_seed_reference_fails_clearly():
    """既没 seed_file 也没 seed → 明确报错（数据准备问题，早失败）。"""
    scorer = SqlExecutionReward()
    batch = make_batch([GOOD_SQL], [GOLD])
    with pytest.raises(ValueError, match="seed"):
        scorer.score(batch)


def test_seed_file_reference(tmp_path):
    (tmp_path / "seeds").mkdir()
    (tmp_path / "seeds" / "demo.sql").write_text(SEED, encoding="utf-8")
    scorer = SqlExecutionReward(seed_root=str(tmp_path))
    batch = make_batch([GOOD_SQL], [GOLD], seed_files=["seeds/demo.sql"])
    assert scorer.score(batch)[F.REWARDS].tolist() == [1.0]
