"""远程训练看门狗：从云端拉日志尾部 + 心跳，过滤出值得看的行。

用法（本机，需已配好免密 SSH 别名）::

    python scripts/preflight/watch_remote.py --host gpu-box --log /path/train.log
    python scripts/preflight/watch_remote.py --host gpu-box --log train.log --heartbeat /path/status.jsonl --watch

- 单次模式（默认）：拉一次、打印报告、退出；
- --watch：循环轮询（--interval 秒），只有新增内容才打印。

它不做任何分析判断 —— 拉回来贴给 Agent 分析，或直接看输出。
错误过滤规则按本项目最常见的问题设计：Traceback / OOM / NaN / CUDA error /
注册失败 / 断言失败。
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
import time
from pathlib import Path

#: 值得立刻关注的行（不区分大小写）
ERROR_PATTERNS = [
    r"traceback \(most recent call last\)",
    r"cuda out of memory",
    r"outofmemoryerror",
    r"\bnan\b",
    r"cuda error",
    r"runtimeerror",
    r"valueerror",
    r"assertionerror",
    r"未注册|not registered",
    r"failed|失败",
]

#: 噪声行：匹配到也往下传（心跳、进度），只是不打错误标记
HEARTBEAT_RE = re.compile(r"^\{.*\}$")  # 单行 JSON（status.jsonl 的行）


def ssh_tail(host: str, remote_path: str, lines: int, timeout: float = 30.0) -> str:
    """拉远端文件尾部。文件不存在时返回空串而不是报错（首次运行常见）。"""
    cmd = [
        "ssh", "-o", "BatchMode=yes", "-o", "ConnectTimeout=10",
        host,
        f"tail -n {lines} {json_shell_quote(remote_path)} 2>/dev/null || echo '__FILE_MISSING__'",
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
    if proc.returncode != 0:
        raise RuntimeError(f"SSH 失败（{host}）：{proc.stderr.strip()[:300]}")
    return proc.stdout


def json_shell_quote(path: str) -> str:
    """把路径包成 shell 单引号形式（路径里有空格/特殊字符也安全）。"""
    return "'" + path.replace("'", "'\\''") + "'"


def classify(lines: list[str]) -> tuple[list[str], list[str]]:
    """分拣：errors（命中错误模式）/ progress（其余非空行）。"""
    errors: list[str] = []
    progress: list[str] = []
    for line in lines:
        stripped = line.rstrip()
        if not stripped or stripped == "__FILE_MISSING__":
            continue
        lowered = stripped.lower()
        if any(re.search(p, lowered) for p in ERROR_PATTERNS):
            errors.append(stripped)
        else:
            progress.append(stripped)
    return errors, progress


def report(host: str, log_path: str, heartbeat_path: str | None,
           lines: int, hb_lines: int) -> str:
    out: list[str] = [f"== 看门狗报告 @ {time.strftime('%Y-%m-%d %H:%M:%S')} =="]

    raw = ssh_tail(host, log_path, lines)
    errors, progress = classify(raw.splitlines())
    if "__FILE_MISSING__" in raw:
        out.append(f"[日志] {log_path} 不存在（训练还没启动？）")
    else:
        out.append(f"[日志] {log_path} 尾部 {lines} 行：错误 {len(errors)} 行，进度 {len(progress)} 行")
        if errors:
            out.append("--- ⚠ 错误行 ---")
            out.extend(f"  {e}" for e in errors[-20:])
        if progress:
            out.append("--- 最近进度 ---")
            out.extend(f"  {p}" for p in progress[-10:])

    if heartbeat_path:
        try:
            hb_raw = ssh_tail(host, heartbeat_path, hb_lines)
        except RuntimeError as exc:
            out.append(f"[心跳] 拉取失败：{exc}")
            hb_raw = ""
        hb_rows = []
        for line in hb_raw.splitlines():
            line = line.strip()
            if HEARTBEAT_RE.match(line):
                try:
                    hb_rows.append(json.loads(line))
                except json.JSONDecodeError:
                    pass
        if hb_rows:
            out.append(f"[心跳] 最近 {len(hb_rows)} 个采样点：")
            out.append("  step   ratio_first   loss    tok/s    step_s")
            for row in hb_rows:
                out.append(
                    f"  {row.get('step', '?'):<6} {row.get('ratio_first', '?')!s:<13}"
                    f" {row.get('loss', '?')!s:<7} {row.get('tok_per_s', '?')!s:<8}"
                    f" {row.get('step_s', '?')}"
                )
            # 一眼可见的异常：ratio_first 偏离 1（logprob 对齐 / 权重同步问题）
            bad = [r for r in hb_rows
                   if isinstance(r.get("ratio_first"), (int, float))
                   and abs(r["ratio_first"] - 1.0) > 0.05]
            if bad:
                out.append(f"  ⚠ {len(bad)} 个采样点 ratio_first 偏离 1 —— "
                           f"检查 sync_weights 接线 / logprob 来源")
        else:
            out.append(f"[心跳] {heartbeat_path} 暂无数据")

    return "\n".join(out)


def main() -> int:
    parser = argparse.ArgumentParser(description="远程训练看门狗")
    parser.add_argument("--host", required=True, help="~/.ssh/config 里的主机别名")
    parser.add_argument("--log", required=True, help="远端训练日志路径")
    parser.add_argument("--heartbeat", default=None, help="远端 status.jsonl 路径（可选）")
    parser.add_argument("--lines", type=int, default=300, help="拉日志尾部行数")
    parser.add_argument("--hb-lines", type=int, default=50, help="拉心跳尾部行数")
    parser.add_argument("--watch", action="store_true", help="循环轮询模式")
    parser.add_argument("--interval", type=int, default=60, help="轮询间隔秒数")
    args = parser.parse_args()

    if not args.watch:
        print(report(args.host, args.log, args.heartbeat, args.lines, args.hb_lines))
        return 0

    print(f"轮询 {args.host}（每 {args.interval}s），Ctrl-C 停止")
    seen = ""
    while True:
        try:
            rep = report(args.host, args.log, args.heartbeat, args.lines, args.hb_lines)
            if rep != seen:            # 只有变化才打印，避免刷屏
                print(rep, flush=True)
                seen = rep
        except RuntimeError as exc:
            print(f"[{time.strftime('%H:%M:%S')}] {exc}", flush=True)
        time.sleep(args.interval)


if __name__ == "__main__":
    sys.exit(main())
