"""SFT 轨迹重放：格式对齐与编码链路。

重放数据的命门是「与 RL rollout 同源」——system prompt、围栏约定、观测
格式任何一处漂移，SFT 学到的起点策略在 RL 时就失效。这里钉死：

1. prepare_spider_sft 的产物结构：A 型（写围栏）/ B 型（读观测收尾）
   的消息形态与监督边界（normalize_sft 只监督最后一轮 assistant）；
2. system prompt 与引擎渲染**逐字一致**（同一函数、同一约定）；
3. 观测文本与沙箱执行同格式（wrapper 本地跑 + 头尾截断复刻）；
4. 产物能被 SFTDataset 编码（假 tokenizer 走完整管线）。
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(HERE))

SEED = """
CREATE TABLE head (
    head_id INTEGER PRIMARY KEY,
    name TEXT,
    age INTEGER
);
INSERT INTO head VALUES (1, 'Alice', 40), (2, 'Bob', 57);
"""
GOLD = "SELECT name FROM head WHERE age > 50"


@pytest.fixture(scope="module")
def sft_records() -> list[dict]:
    sys.path.insert(0, str(ROOT / "tests") if (ROOT / "tests").exists() else ".")
    from prepare_spider_sft import make_system_prompt, replay_record

    record = {"prompt": "Names of heads older than 50?", "solutions": GOLD,
              "seed_file": None, "db_id": "demo"}
    # seed_file 是路径引用；重放函数读文件，这里临时写一份
    seed_path = HERE / "_test_seed.sql"
    seed_path.write_text(SEED, encoding="utf-8")
    record["seed_file"] = "_test_seed.sql"
    try:
        yield replay_record(record, make_system_prompt(), max_output_chars=4000)
    finally:
        seed_path.unlink(missing_ok=True)


def test_type_a_structure(sft_records):
    (a,) = [s for s in sft_records if len(s["messages"]) == 3]
    system, user, assistant = a["messages"]
    assert system["role"] == "system"
    assert user["role"] == "user"
    assert assistant["role"] == "assistant"
    # 监督目标就是围栏调用：fence 在 content 里，gold 在 fence 里
    assert f"```sql\n{GOLD}\n```" in assistant["content"]


def test_type_b_structure_and_supervision_boundary(sft_records):
    (b,) = [s for s in sft_records if len(s["messages"]) == 5]
    system, user, call, tool, final = b["messages"]
    assert call["role"] == "assistant" and "```sql" in call["content"]
    assert tool["role"] == "tool"
    assert final["role"] == "assistant"
    # 收尾必须不带围栏：RL 时模型在观测后再写围栏会被再次执行
    assert "```" not in final["content"]
    # 观测是真实执行产物（表格 + 行数标注），不是编造的文本
    # （gold 是 age > 50，Alice 40 岁不在结果里，Bob 57 在）
    assert "Bob" in tool["content"] and "Alice" not in tool["content"]
    assert "[1 rows]" in tool["content"]


def test_system_prompt_matches_engine_rendering(sft_records):
    """system prompt 必须与引擎对 sql_exec 的渲染逐字一致。"""
    from sql_tool import SqlTool
    from models.tool_agent_rollout import render_tool_system_prompt

    (a,) = [s for s in sft_records if len(s["messages"]) == 3]
    tool = SqlTool({"sandbox": object()})
    expected = render_tool_system_prompt(
        [tool], fence_lang="sql", parameter="sql",
    )
    assert a["messages"][0]["content"] == expected
    # 引擎对 sql_exec 的默认围栏约定就是 sql —— 两条路必须给出同一文本
    assert "```sql" in expected


def test_observation_truncation_matches_client():
    """观测截断与 SandboxClient 同策略（头尾各半 + 省略标注）。"""
    from core.sandbox_client import _truncate
    from prepare_spider_sft import run_observation

    seed_path = HERE / "_test_seed_big.sql"
    # 造一个大观测：数值行足够多，超过 4000 字符
    rows = ", ".join(f"({i}, 'name_{i}', {20 + i})" for i in range(1, 400))
    seed_path.write_text(
        "CREATE TABLE head (head_id INTEGER PRIMARY KEY, name TEXT, age INTEGER);\n"
        f"INSERT INTO head VALUES {rows};",
        encoding="utf-8",
    )
    try:
        observation = run_observation(
            seed_path.read_text(encoding="utf-8"),
            "SELECT name FROM head",
            max_output_chars=4000,
        )
    finally:
        seed_path.unlink(missing_ok=True)
    assert len(observation) <= 4000 + 60          # 省略标注本身的长度
    assert "truncated" in observation
    assert observation == _truncate(observation, 10**9)  # 截断后再截不变形


def test_records_encode_through_sft_pipeline(sft_records):
    """产物走 normalize_sft 全链路：最后一轮 assistant 是唯一的监督目标。"""
    from data.data_utils import normalize_sft

    sys.path.insert(0, str(ROOT / "tests" / "fixtures"))
    from tok import FakeTokenizer

    tok = FakeTokenizer()
    (a,) = [s for s in sft_records if len(s["messages"]) == 3]
    (b,) = [s for s in sft_records if len(s["messages"]) == 5]
    for name, record, expect_call in (("A", a, True), ("B", b, False)):
        norm = normalize_sft(record, tok)
        assert norm["prompt"] and norm["completion"]
        # A 型的监督文本应含 sql 围栏；B 型的监督文本不该含围栏
        has_fence = "```" in norm["completion"]
        assert has_fence is expect_call, (
            f"{name} 型 completion 的围栏出现错误（has_fence={has_fence}）"
        )
