"""Spider .sqlite 库文件 → 训练用的两份材料。

离线准备阶段，每个库跑一次（幂等，产物可直接进数据集文件）：

1. ``sqlite_to_seed(db_path)`` → 建库种子文本（CREATE + INSERT），放进
   训练记录的 ``seed`` 字段。运行时每次 ``sql_exec`` 调用都在沙箱内存里
   ``executescript`` 重建一份，用完即毁。
2. ``build_schema_prompt(db_path)`` → 拼进 prompt 的 schema 段（各表 DDL
   + 每表样本行）。DDL 从 ``sqlite_master`` 原样抽出 —— CREATE TABLE 里
   带着外键定义，模型靠它写 JOIN；样本行让模型知道每列的值长什么样，
   写 WHERE 字面量时不用猜格式。

用法::

    from seed_utils import sqlite_to_seed, build_schema_prompt

    seed = sqlite_to_seed("database/department_management/department_management.sqlite")
    schema_text = build_schema_prompt("database/department_management/department_management.sqlite")
    record = {"prompt": f"{schema_text}\\n\\nQuestion: ...",
              "solutions": "SELECT count(*) FROM head WHERE age > 56",
              "seed": seed}
"""

from __future__ import annotations

import sqlite3
from pathlib import Path

__all__ = ["sqlite_to_seed", "build_schema_prompt", "load_seed"]


def sqlite_to_seed(db_path: str | Path) -> str:
    """整个库 dump 成可 ``executescript`` 的种子文本（DDL + 全部 INSERT）。

    ``iterdump`` 自带 BEGIN TRANSACTION / COMMIT 包裹，批量写入在内存库上
    很快。大库（BIRD 量级）需要外键闭包采样 —— 到那一步再扩展这个函数。
    """
    conn = sqlite3.connect(str(db_path))
    try:
        return "\n".join(conn.iterdump())
    finally:
        conn.close()


def load_seed(db_path: str | Path, cache_dir: str | Path | None = None) -> str:
    """带磁盘缓存的种子读取：``{cache_dir}/{stem}.seed.sql`` 幂等落盘。

    同一个库在训练里会被成千上万次调用引用，种子文本只 dump 一次。
    """
    db_path = Path(db_path)
    if cache_dir is None:
        return sqlite_to_seed(db_path)
    cache_dir = Path(cache_dir)
    cache_dir.mkdir(parents=True, exist_ok=True)
    cache_file = cache_dir / f"{db_path.stem}.seed.sql"
    if cache_file.exists() and cache_file.stat().st_size > 0:
        return cache_file.read_text(encoding="utf-8")
    seed = sqlite_to_seed(db_path)
    cache_file.write_text(seed, encoding="utf-8")
    return seed


def build_schema_prompt(
    db_path: str | Path, *, sample_rows: int = 2, max_cell_chars: int = 40
) -> str:
    """拼 prompt 用的 schema 段：每表 DDL（含外键）+ 样本行。

    ``sample_rows=0`` 可以关掉样本行（纯 DDL 的消融对比用）。
    """
    conn = sqlite3.connect(str(db_path))
    conn.row_factory = sqlite3.Row
    try:
        tables = [
            r[0]
            for r in conn.execute(
                "SELECT name FROM sqlite_master WHERE type='table' "
                "AND name NOT LIKE 'sqlite_%' ORDER BY name"
            )
        ]
        ddl_blocks: list[str] = []
        for table in tables:
            row = conn.execute(
                "SELECT sql FROM sqlite_master WHERE type='table' AND name=?",
                (table,),
            ).fetchone()
            ddl_blocks.append(str(row[0]).strip().rstrip(";") + ";")

            if sample_rows <= 0:
                continue
            rows = conn.execute(
                f'SELECT * FROM "{table}" LIMIT {int(sample_rows)}'
            ).fetchall()
            if not rows:
                continue
            cells = []
            for r in rows:
                values = ", ".join(
                    _cell(v, max_cell_chars) for v in tuple(r)
                )
                cells.append(f"  ({values})")
            ddl_blocks.append(f"-- sample rows: {table}\n" + "\n".join(cells))
        return "\n\n".join(ddl_blocks)
    finally:
        conn.close()


def _cell(value: object, limit: int) -> str:
    if value is None:
        return "NULL"
    text = str(value)
    if len(text) > limit:
        text = text[: limit - 3] + "..."
    return "'" + text.replace("'", "''") + "'"
