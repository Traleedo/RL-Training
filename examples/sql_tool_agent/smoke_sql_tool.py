"""sql_exec 工具 × 真沙箱服务的端到端冒烟。

前置：沙箱服务已起（本地或远程）::

    python scripts/mini_sandbox.py --port 8080        # 本仓库自带
    # 或 sandbox-fusion docker（见 docs/sandbox-setup.md）

用法::

    python examples/sql_tool_agent/smoke_sql_tool.py \
        --sandbox-url https://8080-xxxx.instabox.tech

六步冒烟（全过 = 工具可以在训练里用了）：
  1. 健康检查：沙箱服务可达
  2. 建库 + SELECT：种子灌入 → 表格回传
  3. SQL 写错：错误文本可归因（训练信号，不 INFRA）
  4. 单调用多语句：临时表工作流
  5. 跨调用隔离：上一次的写入这一次查不到
  6. 并发：多实例同时执行互不干扰
"""

from __future__ import annotations

import argparse
import asyncio
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from sql_tool import SqlTool  # noqa: E402
from core.sandbox_client import SandboxClient  # noqa: E402

SEED = """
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


async def main(url: str, token: str | None = None) -> int:
    print(f"沙箱地址：{url}\n")
    tool = SqlTool({"sandbox_url": url, "run_timeout": 15, "max_retries": 1, "token": token})
    passed, failed = 0, 0

    def check(name: str, ok: bool, detail: str = "") -> None:
        nonlocal passed, failed
        mark = "PASS" if ok else "FAIL"
        print(f"[{mark}] {name}" + (f"\n       {detail}" if detail else ""))
        passed, failed = passed + ok, failed + (not ok)

    # ---- 1. 健康检查 -------------------------------------------------
    try:
        probe = SandboxClient(url, run_timeout=10, max_retries=1, token=token)
        await probe.open()
        run = await probe.run_code("print('sandbox ok')")
        check("1. 沙箱可达且能执行代码", run.return_code == 0, run.stdout.strip())
        await probe.close()
    except Exception as exc:  # noqa: BLE001
        check("1. 沙箱可达且能执行代码", False, f"异常：{exc}")
        print("\n沙箱不可达，后续步骤跳过。")
        return 1

    # ---- 2~5. 单实例功能 ---------------------------------------------
    await tool.create("0/0", task={"seed": SEED})
    task_seed = {"seed": SEED}

    r = await tool.execute("0/0", {"sql": "SELECT name, age FROM head ORDER BY age"})
    check(
        "2. 建库 + SELECT 表格回传",
        r.status.value == "ok" and "Alice" in r.text and "57" in r.text,
        r.text.replace("\n", " | ")[:120],
    )

    r = await tool.execute("0/0", {"sql": "SELECT nmae FROM head"})
    check(
        "3. SQL 写错 → 可归因错误文本（非 INFRA）",
        r.status.value == "ok" and "no such column" in r.text.lower(),
        r.text[:120],
    )

    r = await tool.execute(
        "0/0",
        {
            "sql": "CREATE TEMP TABLE old AS SELECT * FROM head WHERE age > 50; "
            "SELECT name FROM old;"
        },
    )
    check(
        "4. 单调用多语句（临时表工作流）",
        r.status.value == "ok" and "Bob" in r.text and "Alice" not in r.text,
        r.text.replace("\n", " | ")[:120],
    )

    await tool.execute("0/0", {"sql": "INSERT INTO head VALUES (9, 'Eve', 20, 1); SELECT count(*) FROM head;"})
    r = await tool.execute("0/0", {"sql": "SELECT count(*) FROM head"})
    # count(*) 的结果表 1 行；值必须是 2 —— 上次 INSERT 的 'Eve'（若持久则为 3）
    body = r.text.replace("\r", "")
    check(
        "5. 跨调用不持久（用完即毁）",
        r.status.value == "ok" and "\n2\n" in body and "[1 rows]" in body,
        body.replace("\n", " | ")[:120],
    )

    # ---- 6. 并发多实例 -----------------------------------------------
    await tool.create("0/1", task=task_seed)
    await tool.create("0/2", task=task_seed)
    results = await asyncio.gather(
        tool.execute("0/1", {"sql": "SELECT max(age) FROM head"}),
        tool.execute("0/2", {"sql": "SELECT min(age) FROM head"}),
        tool.execute("0/0", {"sql": "INSERT INTO head VALUES (8, 'X', 99, 1); SELECT max(age) FROM head;"}),
    )
    ok6 = (
        "57" in results[0].text
        and "40" in results[1].text
        and "99" in results[2].text        # 0/0 的本调用内写入可见
        and tool.last_sql("0/2") == "SELECT min(age) FROM head"
    )
    check(
        "6. 并发多实例互不干扰 + last_sql",
        ok6,
        " | ".join(r.text.replace("\n", " ")[:40] for r in results),
    )

    for iid in ("0/0", "0/1", "0/2"):
        await tool.release(iid)
    await tool.close()

    print(f"\n结果：{passed} 过 / {failed} 挂")
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--sandbox-url", default="http://127.0.0.1:8080")
    parser.add_argument("--token", default=None, help="SANDBOX_TOKEN（服务端开启鉴权时必传）")
    args = parser.parse_args()
    sys.exit(asyncio.run(main(args.sandbox_url, args.token)))
