"""Spider → sql_exec 训练数据准备。

输入（Spider 原始发行版，ModelScope ``ModelM/spider`` 的 spider.zip 解压后）::

    spider/database/{db_id}/{db_id}.sqlite     166 个真实 SQLite 库
    spider/train_spider.json                   7000 条 {db_id, question, query}
    spider/dev.json                            1034 条（当验证集）

输出::

    seeds/{db_id}.sql                          每库一份采样种子（CREATE + INSERT）
    train_sql.jsonl / dev_sql.jsonl            训练记录：
        prompt     = DDL（含样本值注释） + 问题
        solutions  = gold SQL（scorer 执行比对用）
        seed_file  = seeds/{db_id}.sql（SqlTool 按 seed_root 解析）
        db_id      = 库标识（统计/调试用）

每个库的处理：
  1. 采样种子 —— 每表抽前 rows-per-table 行（按 rowid 稳定），序列化成
     一段可 ``executescript`` 的 SQL；超过 max-seed-bytes 则行数减半重试，
     仍超则丢库。外键不强制（SQLite 默认 OFF），悬挂引用无害。
  2. schema prompt —— 从采样库里抽 DDL + 每列 2 个样本值，给模型写
     WHERE 用。样本值和执行数据同源，不会出现「prompt 里见过的值库里没有」。
  3. gold 校验 —— 每条 gold SQL 在采样库上实际执行，要求非空结果。
     这一步同时滤掉依赖未采样行的题目，保证「prompt 看到的世界」和
     「scorer 执行的世界」一致（防 reward 口径分裂）。

用法::

    python examples/sql_tool_agent/prepare_spider.py \
        --spider-root examples/sql_tool_agent/data/spider \
        --out-dir examples/sql_tool_agent
"""

from __future__ import annotations

import argparse
import json
import random
import sqlite3
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent

MAX_QUERY_CHARS = 600
MAX_QUESTION_CHARS = 400
MIN_ROWS_PER_TABLE = 5


# ----------------------------------------------------------------------
# 采样种子
# ----------------------------------------------------------------------
def _user_tables(conn: sqlite3.Connection) -> list[str]:
    rows = conn.execute(
        "SELECT name FROM sqlite_master WHERE type='table' "
        "AND name NOT LIKE 'sqlite_%' ORDER BY name"
    ).fetchall()
    return [r[0] for r in rows]


def build_sampled_seed(
    db_path: Path, rows_per_table: int
) -> tuple[str, sqlite3.Connection] | None:
    """从原库采样生成种子 SQL，并在 :memory: 库上验证可重建。

    返回 (种子文本, 采样库连接)；库不可用（损坏/空表）返回 None。
    连接交给调用方继续用于 schema prompt 和 gold 校验，用完关闭。
    """
    src = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
    src.text_factory = lambda b: b.decode("utf-8", "replace")
    try:
        tables = _user_tables(src)
        if not tables:
            return None
        creates = {
            name: sql
            for name, sql in src.execute(
                "SELECT name, sql FROM sqlite_master WHERE type='table' "
                "AND name NOT LIKE 'sqlite_%'"
            ).fetchall()
        }
        parts = ["PRAGMA foreign_keys=OFF;"]
        for name in tables:
            parts.append(creates[name].rstrip(";") + ";")
            rows = src.execute(
                f"SELECT * FROM \"{name}\" ORDER BY rowid LIMIT {rows_per_table}"
            ).fetchall()
            if not rows:
                continue
            cols = [d[1] for d in src.execute(f'PRAGMA table_info("{name}")')]
            collist = ", ".join(f'"{c}"' for c in cols)
            for row in rows:
                vals = ", ".join(
                    "NULL" if v is None else repr(v) if isinstance(v, str)
                    else str(v)
                    for v in row
                )
                parts.append(f'INSERT INTO "{name}" ({collist}) VALUES ({vals});')
        seed = "\n".join(parts)
        mem = sqlite3.connect(":memory:")
        mem.executescript(seed)          # 可重建性验证（坏了在这里炸）
        return seed, mem
    except sqlite3.Error:
        try:
            src.close()
        except sqlite3.Error:
            pass
        return None


def shrink_seed_to_fit(
    db_path: Path, max_payload_bytes: int, start_rows: int
) -> tuple[str, sqlite3.Connection] | None:
    """行数从上限逐级减半，直到种子**压缩后**（gzip+base64，wrapper 实际
    传输的大小）不超过 max_payload_bytes —— 沙箱对单次 code 有长度限制
    （mini_sandbox 默认 20000 字符），以压缩后口径验收才和线上一致。"""
    import base64
    import gzip

    rows = max(start_rows, MIN_ROWS_PER_TABLE)
    while rows >= MIN_ROWS_PER_TABLE:
        built = build_sampled_seed(db_path, rows)
        if built is None:
            return None
        seed, conn = built
        payload = base64.b64encode(gzip.compress(seed.encode("utf-8"), 9))
        if len(payload) <= max_payload_bytes:
            return seed, conn
        conn.close()
        rows //= 2
    return None


# ----------------------------------------------------------------------
# schema prompt
# ----------------------------------------------------------------------
def build_schema_prompt(conn: sqlite3.Connection, sample_rows: int = 2) -> str:
    """DDL（含外键）+ 每表样本值注释。从采样库抽，与执行数据同源。"""
    blocks: list[str] = []
    for name, sql in conn.execute(
        "SELECT name, sql FROM sqlite_master WHERE type='table' "
        "AND name NOT LIKE 'sqlite_%' ORDER BY name"
    ).fetchall():
        blocks.append(sql.rstrip(";") + ";")
        cols = [d[1] for d in conn.execute(f'PRAGMA table_info("{name}")')]
        if not cols or sample_rows <= 0:
            continue
        samples: list[str] = []
        for col in cols:
            vals = [
                r[0]
                for r in conn.execute(
                    f'SELECT DISTINCT "{col}" FROM "{name}" '
                    f'WHERE "{col}" IS NOT NULL LIMIT {sample_rows}'
                )
            ]
            if vals:
                shown = ", ".join(repr(v) for v in vals)
                samples.append(f"{col}: {shown}")
        if samples:
            blocks.append("-- samples  " + ";  ".join(samples))
    return "\n".join(blocks)


# ----------------------------------------------------------------------
# 主流程
# ----------------------------------------------------------------------
def load_questions(path: Path) -> list[dict]:
    raw = json.loads(path.read_text(encoding="utf-8"))
    return [
        {"db_id": q["db_id"], "question": str(q["question"]).strip(),
         "query": str(q["query"]).strip()}
        for q in raw
    ]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--spider-root", type=Path,
                        default=ROOT / "data" / "spider")
    parser.add_argument("--out-dir", type=Path, default=ROOT)
    parser.add_argument("--rows-per-table", type=int, default=64,
                        help="种子每表采样行数上限（超大小限制会自动减半）")
    parser.add_argument("--max-payload-bytes", type=int, default=14_000,
                        help="种子 gzip+base64 后的大小上限（字节），"
                             "留出 wrapper 开头，保证单次 /run_code "
                             "不超过沙箱的 code 长度限制")
    parser.add_argument("--max-per-db", type=int, default=8,
                        help="每个库最多进多少条训练题（平衡库间分布）")
    parser.add_argument("--train-limit", type=int, default=2000)
    parser.add_argument("--dev-limit", type=int, default=300)
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()

    random.seed(args.seed)
    out = args.out_dir
    seeds_dir = out / "seeds"
    seeds_dir.mkdir(parents=True, exist_ok=True)
    db_root = args.spider_root / "database"

    stats: Counter[str] = Counter()
    written_seeds: set[str] = set()

    def process_split(name: str, questions: list[dict], limit: int) -> list[dict]:
        by_db: dict[str, list[dict]] = {}
        for q in questions:
            by_db.setdefault(q["db_id"], []).append(q)
        for qs in by_db.values():
            random.shuffle(qs)

        kept: list[dict] = []
        for db_id, qs in sorted(by_db.items()):
            db_path = db_root / db_id / f"{db_id}.sqlite"
            if not db_path.exists():
                stats[f"{name}:库文件缺失"] += len(qs)
                continue
            built = shrink_seed_to_fit(db_path, args.max_payload_bytes,
                                       args.rows_per_table)
            if built is None:
                stats[f"{name}:种子构建失败"] += len(qs)
                continue
            seed, mem = built
            if db_id not in written_seeds:
                (seeds_dir / f"{db_id}.sql").write_text(seed, encoding="utf-8")
                written_seeds.add(db_id)

            schema = build_schema_prompt(mem)
            n_kept_db = 0
            for q in qs:
                if n_kept_db >= args.max_per_db or len(kept) >= limit:
                    stats[f"{name}:超额跳过"] += 1
                    continue
                if len(q["question"]) > MAX_QUESTION_CHARS:
                    stats[f"{name}:问题过长"] += 1
                    continue
                if not q["query"].lower().lstrip("() \n\t").startswith("select"):
                    stats[f"{name}:非SELECT"] += 1
                    continue
                if len(q["query"]) > MAX_QUERY_CHARS:
                    stats[f"{name}:SQL过长"] += 1
                    continue
                try:
                    cur = mem.execute(q["query"])
                    rows = cur.fetchall()
                except sqlite3.Error:
                    stats[f"{name}:gold在采样库执行失败"] += 1
                    continue
                if not rows:
                    stats[f"{name}:gold结果为空"] += 1
                    continue
                prompt = (
                    f"{schema}\n\n"
                    f"Question: {q['question']}\n"
                    "Write a SQLite query to answer the question."
                )
                kept.append({
                    "prompt": prompt,
                    "solutions": q["query"],
                    "seed_file": f"seeds/{db_id}.sql",
                    "db_id": db_id,
                })
                n_kept_db += 1
            mem.close()
        return kept

    train = process_split(
        "train", load_questions(args.spider_root / "train_spider.json"),
        args.train_limit,
    )
    dev = process_split(
        "dev", load_questions(args.spider_root / "dev.json"), args.dev_limit
    )

    random.shuffle(train)
    for fname, records in (("train_sql.jsonl", train), ("dev_sql.jsonl", dev)):
        with (out / fname).open("w", encoding="utf-8") as fh:
            for rec in records:
                fh.write(json.dumps(rec, ensure_ascii=False) + "\n")

    print(f"\n产出：train {len(train)} 条 -> train_sql.jsonl；"
          f"dev {len(dev)} 条 -> dev_sql.jsonl；"
          f"种子 {len(written_seeds)} 个库 -> seeds/")
    if stats:
        print("丢弃统计：")
        for reason, n in stats.most_common():
            print(f"  {reason}: {n}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
