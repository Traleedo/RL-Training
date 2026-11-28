from __future__ import annotations

import csv
import json
import logging
from pathlib import Path
from typing import Any

__all__ = ["load_rows"]

logger = logging.getLogger(__name__)


def load_rows(source: dict[str, Any]) -> list[dict[str, Any]]:
    if not isinstance(source, dict):
        raise TypeError(f"source 应是 dict，收到 {type(source).__name__}")
    kind = source.get("type")
    if kind == "file":
        return _from_file(str(source["path"]))
    if kind == "hub":
        return _from_hub(source)
    if kind == "memory":
        return _from_memory(source.get("records"))
    raise ValueError(f"未知来源类型 {kind!r}；支持 file / hub / memory")


def _from_file(path: str) -> list[dict[str, Any]]:
    file = Path(path)
    if not file.is_file():
        raise FileNotFoundError(
            f"数据集文件不存在：{file}\n"
            f"（相对路径按进程当前工作目录解析。configs/ 里的 path 建议写成"
            f"相对仓库根目录的路径，脚本会从根目录运行。）"
        )
    text = file.read_text(encoding="utf-8")
    stripped = text.lstrip()

    if stripped.startswith("["):                          # JSON 数组（按内容探测）
        return _json_array(text, file)
    if file.suffix.lower() == ".csv":
        return _csv_rows(text, file)
    return _jsonl_rows(text, file)                        # 其余一律按 JSONL


def _json_array(text: str, file: Path) -> list[dict[str, Any]]:
    try:
        payload = json.loads(text)
    except json.JSONDecodeError as exc:
        raise ValueError(f"{file} 不是合法的 JSON：{exc}") from exc
    if not isinstance(payload, list):
        raise ValueError(
            f"{file} 的顶层应为数组（``[{{...}}, ...]``），"
            f"收到 {type(payload).__name__}。\n"
            f"如果文件是一行一个 JSON 对象，去掉最外层的花括号存成 .jsonl 即可。"
        )
    rows: list[dict[str, Any]] = []
    for index, row in enumerate(payload):
        if not isinstance(row, dict):
            raise ValueError(f"{file}[{index}] 应为 JSON 对象，收到 {type(row).__name__}")
        rows.append(row)
    return rows


def _jsonl_rows(text: str, file: Path) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for lineno, line in enumerate(text.splitlines(), 1):
        line = line.strip()
        if not line:
            continue
        try:
            row = json.loads(line)
        except json.JSONDecodeError as exc:
            raise ValueError(f"{file}:{lineno} 不是合法的 JSON：{exc}") from exc
        if not isinstance(row, dict):
            raise ValueError(f"{file}:{lineno} 应为 JSON 对象，收到 {type(row).__name__}")
        rows.append(row)
    return rows


def _csv_rows(text: str, file: Path) -> list[dict[str, Any]]:
    rows = list(csv.DictReader(text.splitlines()))
    if not rows:
        raise ValueError(f"{file} 的 CSV 里没有数据行（有表头吗？）")
    return rows

def _from_hub(source: dict[str, Any]) -> list[dict[str, Any]]:
    repo = str(source["repo"])
    split = source.get("split") or "train"
    field = source.get("field")

    hf_error: BaseException
    try:
        from datasets import load_dataset

        # 有的 repo 有多个配置（如 openai/gsm8k 的 "main"），必须显式指定
        name = source.get("config")
        ds = (
            load_dataset(repo, name, split=split)
            if name
            else load_dataset(repo, split=split)
        )
    except Exception as exc:  # noqa: BLE001 — 网络/仓库/没装 datasets 都算「这个源不可用」
        hf_error = exc
        logger.warning("从 HuggingFace 下载数据集 %s 失败：%s", repo, exc)
    else:
        return _collect_hub_rows(ds, field, repo, "HuggingFace")

    # HF 失败 → ModelScope 兜底（与模型的加载顺序一致，见 models/hf_common.py）
    try:
        from modelscope.msdatasets import MsDataset
    except ImportError:
        raise RuntimeError(
            f"从 HuggingFace 下载数据集 {repo} 失败，而 modelscope 未安装，无法 fallback。\n"
            f"  HF 失败原因：{hf_error}\n"
            f"  两条出路任选：pip install datasets（HuggingFace），"
            f"或 pip install modelscope（国内网络）。"
        ) from hf_error

    ms_id = source.get("modelscope") or repo
    try:
        ds = MsDataset.load(ms_id, split=split)
    except Exception as ms_exc:  # noqa: BLE001
        raise RuntimeError(
            f"从 HuggingFace 与 ModelScope 下载数据集 {repo} 都失败了。\n"
            f"  HuggingFace（{repo}）：{hf_error}\n"
            f"  ModelScope（{ms_id}）：{ms_exc}\n"
            f"  字段名不对时检查 source 里的 field；split 不对时检查 split。"
        ) from ms_exc
    return _collect_hub_rows(ds, field, ms_id, "ModelScope")


def _collect_hub_rows(ds: Any, field: str | None, name: str, origin: str) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for row in ds:
        if isinstance(row, dict) and isinstance(row.get("_value"), dict):
            row = dict(row["_value"])
        elif not isinstance(row, dict):
            row = dict(row)
        rows.append(row)
    if not rows:
        raise RuntimeError(f"{origin} 数据集 {name} 是空的（split 对吗？）")
    if field:
        missing = [i for i, row in enumerate(rows) if field not in row]
        if len(missing) == len(rows):
            keys = sorted(rows[0])[:12]
            raise KeyError(
                f"{origin} 数据集 {name} 里找不到字段 {field!r}；这一行的字段有 {keys}。"
                f"检查 source 里的 field。"
            )
        rows = [row for i, row in enumerate(rows) if i not in set(missing)]
        rows = [{field: row[field]} for row in rows]
    return rows


def _from_memory(records: Any) -> list[Any]:
    """memory 来源：测试正门 / 调用方注入。

    dict 逐个浅拷贝（保护调用方的类级共享数据）；str 等其他形态原样
    放行 —— prompt-only 的合法输入就有裸字符串（jsonl 里一行 ``"A"``
    解析出来也是 str），语义归一与 fail-fast 归 L2 的 normalize。
    """
    if records is None:
        raise ValueError("memory 来源缺 records 字段")
    if isinstance(records, dict):                          # 允许传 {"records": ...} 的外壳
        records = records.get("records")
    return [dict(row) if isinstance(row, dict) else row for row in records]
