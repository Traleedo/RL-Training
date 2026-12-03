"""sql_exec 工具的全链路测试。

假沙箱 = 本机子进程跑 wrapper（与真沙箱同协议、同归因语义），
不需要起沙箱服务。种子数据用 sqlite3 现建小库，不依赖 Spider 下载。
"""

from __future__ import annotations

import asyncio
import sqlite3
import sys
import tempfile
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from sql_tool import SqlTool, build_sql_wrapper, last_result_rows  # noqa: E402
from seed_utils import build_schema_prompt, sqlite_to_seed  # noqa: E402
from core.base_tool import ToolStatus  # noqa: E402
from core.sandbox_client import RunResult  # noqa: E402


# =====================================================================
# 假沙箱：与 SandboxClient.run_code 同签名，本机子进程执行 wrapper
# =====================================================================
class LocalPythonSandbox:
    """``SandboxClient`` 的测试替身。 Finished/RuntimeError 都映射 OK，
    与真 client 的归因表一致（代码错误 = 训练信号，不是 INFRA）。"""

    def __init__(self, timeout: float = 10.0):
        self._timeout = timeout

    async def open(self) -> None:  # pragma: no cover - 无状态
        pass

    async def close(self) -> None:  # pragma: no cover - 无状态
        pass

    async def run_code(self, code: str, *, language: str = "python", stdin: str = ""):
        import asyncio as _asyncio

        proc = await _asyncio.create_subprocess_exec(
            sys.executable, "-c", code,
            stdout=_asyncio.subprocess.PIPE,
            stderr=_asyncio.subprocess.PIPE,
        )
        try:
            out, err = await _asyncio.wait_for(proc.communicate(), self._timeout)
        except _asyncio.TimeoutError:
            proc.kill()
            await proc.communicate()
            return RunResult(status=ToolStatus.TIMEOUT, stderr="timeout")
        return RunResult(
            status=ToolStatus.OK,
            stdout=out.decode("utf-8", "replace"),
            stderr=err.decode("utf-8", "replace"),
            return_code=proc.returncode,
        )


# =====================================================================
# 夹具：一个小库（两张表 + 外键），模拟 Spider 单库
# =====================================================================
@pytest.fixture()
def seed_sql() -> str:
    with tempfile.TemporaryDirectory() as tmp:
        db = Path(tmp) / "demo.sqlite"
        conn = sqlite3.connect(db)
        conn.executescript(
            """
            CREATE TABLE department (department_id INTEGER PRIMARY KEY, name TEXT);
            CREATE TABLE head (
                head_id INTEGER PRIMARY KEY,
                name TEXT,
                age INTEGER,
                department_id INTEGER,
                FOREIGN KEY (department_id) REFERENCES department(department_id)
            );
            INSERT INTO department VALUES (1, 'Security'), (2, 'Finance');
            INSERT INTO head VALUES (1, 'Alice', 40, 1), (2, 'Bob', 57, 2);
            """
        )
        conn.close()
        yield sqlite_to_seed(db)


@pytest.fixture()
def tool(seed_sql):
    sandbox = LocalPythonSandbox()
    sql_tool = SqlTool(config={"sandbox": sandbox, "max_rows": 20, "run_timeout": 10})
    return sql_tool


async def _open_task(tool, seed):
    await tool.create("0/0", task={"seed": seed})


def run(coro):
    return asyncio.run(coro)


# =====================================================================
# wrapper 层
# =====================================================================
def test_wrapper_embeds_payloads_verbatim(seed_sql, tool):
    """种子带引号/分号/换行都安全 —— gzip+base64 载荷 + complete_statement。"""
    tricky_seed = seed_sql + '\nINSERT INTO head VALUES (3, "O\'Brian; Jr", 30, 1);'
    wrapper = build_sql_wrapper(tricky_seed, "SELECT 1; SELECT 2;", max_rows=5)
    compile(wrapper, "<wrapper>", "exec")          # 至少是合法 Python
    # 载荷经压缩嵌入，只有 run 过才证明解码正确 —— 走一遍假沙箱
    import re as _re
    payload = _re.search(r'b64decode\((.+?)\)', wrapper).group(1)
    assert "'" in payload                          # repr 形式的字面量还在
    run(_open_task(tool, tricky_seed))
    result = run(tool.execute("0/0", {"sql": "SELECT count(*) FROM head"}))
    # 损坏/转义错误会在这里炸：O'Brian 行正常入库 → count = 3
    assert result.text.splitlines()[1].strip() == "3"


def test_last_result_rows_parser():
    assert last_result_rows("a\nb\n[3 rows]") == 3
    assert last_result_rows("a\nb\n[20 rows] (truncated at 20)") == 20
    assert last_result_rows("NO_RESULT") == -1


def test_wrapper_payload_fits_sandbox_limit(seed_sql):
    """大种子压缩后仍要塞得进沙箱的 code 长度限制（mini_sandbox 20000 字符）。"""
    import gzip, base64
    big_seed = seed_sql * 400                      # ~700KB 文本
    wrapper = build_sql_wrapper(big_seed, "SELECT 1;")
    assert len(wrapper) < 20000


# =====================================================================
# execute 全链路（假沙箱）
# =====================================================================
def test_execute_returns_table(tool, seed_sql):
    run(_open_task(tool, seed_sql))
    result = run(tool.execute("0/0", {"sql": "SELECT name, age FROM head ORDER BY age"}))
    assert result.status is ToolStatus.OK
    assert result.reward == 0.0                     # outcome-only 约定
    assert "name\tage" in result.text
    assert "Alice\t40" in result.text
    assert "[2 rows]" in result.text
    assert tool.last_sql("0/0") == "SELECT name, age FROM head ORDER BY age"


def test_single_call_temp_table_workflow(tool, seed_sql):
    """单次调用内的多语句探索：建临时表 → 再查 —— v1 核心工作流。"""
    run(_open_task(tool, seed_sql))
    script = (
        "CREATE TEMP TABLE old_heads AS "
        "SELECT name, age FROM head WHERE age > 50;"
        "SELECT h.name, d.name AS dept FROM old_heads h "
        "JOIN department d ON d.department_id = 2;"
    )
    result = run(tool.execute("0/0", {"sql": script}))
    assert result.status is ToolStatus.OK
    assert "Bob" in result.text and "Finance" in result.text


def test_writes_do_not_persist_across_calls(tool, seed_sql):
    """跨调用不持久：上一次 INSERT 的行这次查不到 —— 用完即毁语义。"""
    run(_open_task(tool, seed_sql))
    first = run(tool.execute("0/0", {"sql": "INSERT INTO head VALUES (9, 'Eve', 20, 1); SELECT count(*) FROM head;"}))
    assert first.text.splitlines()[1] == "3"        # 本调用内可见
    second = run(tool.execute("0/0", {"sql": "SELECT count(*) FROM head"}))
    assert second.text.splitlines()[1] == "2"       # 新调用回到原始库


def test_sql_error_is_attributable_feedback(tool, seed_sql):
    """SQL 写错 → OK 状态 + 可归因文本（训练信号，不丢轨迹）。"""
    run(_open_task(tool, seed_sql))
    result = run(tool.execute("0/0", {"sql": "SELECT nmae FROM head"}))
    assert result.status is ToolStatus.OK
    assert result.text.startswith("SQL error")
    assert tool.last_sql("0/0") is None             # 失败不记 last_sql


def test_no_select_reports_no_result(tool, seed_sql):
    run(_open_task(tool, seed_sql))
    result = run(tool.execute("0/0", {"sql": "INSERT INTO head VALUES (5, 'X', 1, 1)"}))
    assert result.status is ToolStatus.OK
    assert "NO_RESULT" in result.text


# =====================================================================
# 状态与错误路径
# =====================================================================
def test_bad_params(tool):
    run(_open_task(tool, "SELECT 1"))
    for params in ({}, {"sql": 123}, {"sql": "   "}):
        result = run(tool.execute("0/0", params))
        assert result.status is ToolStatus.BAD_PARAMS


def test_missing_seed_is_infra(tool):
    """create 没跑过 → INFRA（轨迹级状态错误，不归因模型）。"""
    result = run(tool.execute("0/0", {"sql": "SELECT 1"}))
    assert result.status is ToolStatus.INFRA


def test_missing_seed_in_task_fails_create(tool):
    """数据准备忘了灌 seed → create 阶段就炸（INFRA 丢弃，早失败）。"""
    with pytest.raises(ValueError, match="seed"):
        run(tool.create("0/0", task={"prompt": "..."}))


def test_seed_file_reference_resolves(tmp_path, seed_sql):
    """Spider 式共库引用：记录只带 seed_file 路径，工具按 seed_root 读文件。"""
    (tmp_path / "seeds").mkdir()
    (tmp_path / "seeds" / "demo.sql").write_text(seed_sql, encoding="utf-8")
    sql_tool = SqlTool(config={
        "sandbox": LocalPythonSandbox(),
        "seed_root": str(tmp_path),
        "run_timeout": 10,
    })
    run(sql_tool.create("0/0", task={"seed_file": "seeds/demo.sql"}))
    result = run(sql_tool.execute("0/0", {"sql": "SELECT name FROM head ORDER BY head_id"}))
    assert result.status is ToolStatus.OK and "Alice" in result.text


def test_seed_file_missing_raises_with_path(tmp_path):
    """seed_file 指向不存在的文件 → create 报错并带路径（早失败可定位）。"""
    sql_tool = SqlTool(config={
        "sandbox": LocalPythonSandbox(),
        "seed_root": str(tmp_path),
        "run_timeout": 10,
    })
    with pytest.raises(ValueError, match="seed_file"):
        run(sql_tool.create("0/0", task={"seed_file": "seeds/ghost.sql"}))


def test_inline_seed_takes_priority(tmp_path, seed_sql):
    """task 里同时有 seed 和 seed_file → 内联优先（不读文件）。"""
    (tmp_path / "seeds").mkdir()
    (tmp_path / "seeds" / "demo.sql").write_text("CREATE TABLE other(x);", encoding="utf-8")
    sql_tool = SqlTool(config={
        "sandbox": LocalPythonSandbox(),
        "seed_root": str(tmp_path),
        "run_timeout": 10,
    })
    run(sql_tool.create("0/0", task={"seed": seed_sql, "seed_file": "seeds/demo.sql"}))
    result = run(sql_tool.execute("0/0", {"sql": "SELECT count(*) FROM head"}))
    assert result.status is ToolStatus.OK           # 用的是内联种子，head 表存在


def test_release_clears_state(tool, seed_sql):
    run(_open_task(tool, seed_sql))
    run(tool.execute("0/0", {"sql": "SELECT 1"}))
    run(tool.release("0/0"))
    assert tool.last_sql("0/0") is None
    assert run(tool.execute("0/0", {"sql": "SELECT 1"})).status is ToolStatus.INFRA


def test_instances_are_isolated(tool, seed_sql):
    """两个实例同工具：各查各的种子（同一种子时结果一致，状态互不污染）。"""
    run(_open_task(tool, seed_sql))
    run(tool.create("0/1", task={"seed": seed_sql}))
    run(tool.execute("0/0", {"sql": "INSERT INTO head VALUES (8, 'Z', 1, 1); SELECT count(*) FROM head;"}))
    result = run(tool.execute("0/1", {"sql": "SELECT count(*) FROM head"}))
    assert result.text.splitlines()[1] == "2"       # 0/1 不受 0/0 的写入影响


# =====================================================================
# seed_utils
# =====================================================================
def test_build_schema_prompt_contains_ddl_and_samples(tmp_path):
    db = tmp_path / "demo.sqlite"
    conn = sqlite3.connect(db)
    conn.executescript(
        """
        CREATE TABLE head (head_id INTEGER PRIMARY KEY, name TEXT, age INTEGER);
        INSERT INTO head VALUES (1, 'Alice', 40), (2, 'Bob', 57), (3, 'Cara', 61);
        """
    )
    conn.close()
    prompt = build_schema_prompt(db)
    assert "CREATE TABLE head" in prompt
    assert "PRIMARY KEY" in prompt
    assert "'Alice'" in prompt                       # 样本行（默认 2 行：Alice/Bob）
    assert "'Cara'" not in prompt                    # 第 3 行超出样本数
    assert "'Cara'" not in build_schema_prompt(db, sample_rows=0)
