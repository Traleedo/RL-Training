"""云端预检脚本：从环境到训练循环逐层点亮，第一处红灯就停。

用法（云端机器上，仓库根目录）::

    pip install -r requirements.txt
    python scripts/preflight/preflight_cloud.py --all
    python scripts/preflight/preflight_cloud.py --stage 3   # 单跑某一层

五个 stage，按成本从低到高：

  0  环境矩阵         版本表 + vllm 可用性（~1 min，CPU）
  1  导入与注册表     py_compile 全仓 + 注册名齐全（~1 min，CPU）
  2  数据层回归       pytest 子集（存在时）+ 真实 tokenize 断言（~2 min，CPU）
  3  vLLM 引擎冒烟    生成契约 / sync_weights / 睡眠唤醒（~5 min，单卡）
  4  端到端 train_step  GRPO 两步，★train/ratio_first ≈ 1（~10 min，单卡）

Stage 4 的灵魂断言：step2 的 ratio_first ≈ 1。如果 trainer 没把更新后的
权重推给 vLLM（sync_weights 缺失），step1 结束后策略已前进而 vLLM 还拿
旧权重采样，ratio 会系统性偏离 1 —— 小模型上不用 OOM 就能暴露这个静默 bug。

每个 stage 输出 PASS/FAIL + 失败现场；全部结果汇总成一张表，退出码非 0
表示有失败。心跳文件（--status-file）在 stage 4 每步追加一行 JSON，
供 watch_remote.py / 看门狗消费。
"""

from __future__ import annotations

import argparse
import json
import os
import py_compile
import subprocess
import sys
import tempfile
import time
import traceback
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
for p in (str(ROOT / "src"), str(ROOT)):
    if p not in sys.path:
        sys.path.insert(0, p)

RESULTS: list[dict] = []


def stage(num: int, name: str):
    """stage 装饰器：计时、抓异常、记录结果。失败即止由 main 控制。"""

    def deco(fn):
        def wrapper(*args, **kwargs):
            print(f"\n{'=' * 62}\nStage {num}: {name}\n{'=' * 62}")
            t0 = time.perf_counter()
            try:
                fn(*args, **kwargs)
                RESULTS.append(
                    {"stage": num, "name": name, "status": "PASS",
                     "seconds": round(time.perf_counter() - t0, 1), "error": ""}
                )
                print(f"\n>>> Stage {num} PASS（{time.perf_counter() - t0:.1f}s）")
                return True
            except Exception as exc:  # noqa: BLE001 —— 预检就是要抓一切
                RESULTS.append(
                    {"stage": num, "name": name, "status": "FAIL",
                     "seconds": round(time.perf_counter() - t0, 1),
                     "error": f"{type(exc).__name__}: {exc}"}
                )
                print(f"\n>>> Stage {num} FAIL：{type(exc).__name__}: {exc}")
                traceback.print_exc()
                return False
        return wrapper
    return deco


def check(cond: bool, message: str) -> None:
    """断言助手：失败信息直接可读，不留裸 assert。"""
    if not cond:
        raise AssertionError(message)
    print(f"  ✓ {message}")


# =====================================================================
# Stage 0 — 环境矩阵
# =====================================================================
@stage(0, "环境矩阵")
def stage0(_args=None) -> None:
    import torch

    versions = {
        "python": sys.version.split()[0],
        "torch": torch.__version__,
        "cuda_available": torch.cuda.is_available(),
        "cuda_version": torch.version.cuda or "-",
        "gpu": (torch.cuda.get_device_name(0) if torch.cuda.is_available() else "-"),
        "vram_gb": (
            round(torch.cuda.get_device_properties(0).total_memory / 2**30, 1)
            if torch.cuda.is_available() else 0.0
        ),
    }
    for mod in ("vllm", "accelerate", "transformers", "omegaconf", "datasets"):
        try:
            m = __import__(mod)
            versions[mod] = getattr(m, "__version__", "?")
        except ImportError as exc:
            versions[mod] = f"缺失（{exc}）"

    print(json.dumps(versions, indent=2, ensure_ascii=False))
    check(versions["cuda_available"] is True, "CUDA 可用")

    def _present(mod: str, why: str) -> None:
        v = versions.get(mod, "")
        check(isinstance(v, str) and not v.startswith("缺失"),
              f"{mod} 已安装（{why}）；当前：{v or '未探测'}")

    _present("vllm", "采样引擎")
    _present("accelerate", "VLLMGeneration / DistributedBackend 依赖")

    # transformers 版本漂移只警告不阻断：5.x 有 tokenizer/chat-template API 变化，
    # 项目按 4.x 验证，跑挂了优先怀疑这里。
    tv = versions.get("transformers", "")
    if isinstance(tv, str) and tv.startswith("5."):
        print(f"  ⚠ transformers {tv} 是 5.x（requirements 约束 <5）："
              f"chat template / tokenizer API 可能有行为差异，失败先怀疑这里")

    from generation.import_utils import is_vllm_available
    check(is_vllm_available(), "generation.import_utils.is_vllm_available() == True")


# =====================================================================
# Stage 1 — 导入与注册表
# =====================================================================
@stage(1, "导入与注册表")
def stage1(_args) -> None:
    n_compiled = 0
    for path in (ROOT / "src").rglob("*.py"):
        py_compile.compile(str(path), doraise=True)
        n_compiled += 1
    print(f"  ✓ py_compile 全部通过（{n_compiled} 个文件）")

    import components  # noqa: F401  触发组件注册
    import data  # noqa: F401
    import models  # noqa: F401  vllm 在云端可用，这里会真正 import rollout_vllm
    from core.registry import is_registered

    for kind, name in (
        ("rollout", "hf"), ("rollout", "vllm"), ("rollout", "tool_agent"),
        ("dataset", "sft"), ("dataset", "preference"),
    ):
        check(is_registered(kind, name), f"注册齐全：{kind}/{name}")


# =====================================================================
# Stage 2 — 数据层回归
# =====================================================================
@stage(2, "数据层回归")
def stage2(args) -> None:
    # ① pytest 子集（tests/ 在仓库里才跑；用户可能没提交测试）
    test_files = [
        "tests/test_dataset.py", "tests/test_data_trl_format.py",
        "tests/test_prompt_source.py", "tests/test_batch.py",
    ]
    existing = [f for f in test_files if (ROOT / f).exists()]
    if existing:
        env = {**os.environ, "HF_HUB_OFFLINE": "1", "TRANSFORMERS_OFFLINE": "1"}
        proc = subprocess.run(
            [sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", *existing],
            cwd=str(ROOT), env=env, capture_output=True, text=True, timeout=600,
        )
        tail = proc.stdout.strip().splitlines()[-3:] if proc.stdout else []
        print("  pytest:", " | ".join(tail))
        check(proc.returncode == 0, f"pytest 子集通过（{len(existing)} 个文件）")
    else:
        print("  ⚠ tests/ 不在仓库里（未提交），跳过 pytest，走内联检查")

    # ② 内联：真实 tokenizer 走一遍 数据文件 → 归一 → token 边界
    from transformers import AutoTokenizer

    from data.datasets import SFTDataset
    from core import interfaces as F

    tok = AutoTokenizer.from_pretrained(args.model)
    with tempfile.TemporaryDirectory() as td:
        sample = Path(td) / "sft.jsonl"
        sample.write_text(
            '{"prompt": "1+1等于几？", "response": "等于 2"}\n'
            '{"prompt": "天空为什么是蓝的？", "response": "瑞利散射"}\n'
            '{"messages": [{"role": "user", "content": "讲个笑话"},'
            ' {"role": "assistant", "content": "哈哈"}]}\n',
            encoding="utf-8",
        )
        ds = SFTDataset(source={"type": "file", "path": str(sample)})
        ds.bind_tokenizer(tok)
        batch = ds.build_batch([0, 1, 2])
        check(len(batch) == 3, f"3 行样本全部产出（messages 型行也被接受），B={len(batch)}")
        check(F.INPUT_IDS in batch.tensors and F.RESPONSE_MASK in batch.tensors,
              "token 边界字段齐全")
        # Qwen2.5 没有 enable_thinking 这个 chat_template_kwargs；确认传入不炸
        ds2 = SFTDataset(
            source={"type": "file", "path": str(sample)},
            chat_template_kwargs={"enable_thinking": False},
        )
        ds2.bind_tokenizer(tok)
        ds2.build_batch([0])
        print("  ✓ Qwen2.5 对 enable_thinking kwarg 不炸（被模板忽略）")


# =====================================================================
# Stage 3 — vLLM 引擎冒烟
# =====================================================================
@stage(3, "vLLM 引擎冒烟")
def stage3(args) -> None:
    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer

    from core import interfaces as F
    from generation.import_utils import is_vllm_available
    from models.rollout_vllm import VllmRolloutEngine

    check(is_vllm_available(), "vllm 可导入")
    model_name = args.model
    print(f"  加载 actor（{model_name}，bf16）……")
    tokenizer = AutoTokenizer.from_pretrained(model_name)
    actor = AutoModelForCausalLM.from_pretrained(
        model_name, torch_dtype=torch.bfloat16, attn_implementation="sdpa",
    ).cuda()

    engine = VllmRolloutEngine(
        model=actor,
        tokenizer=tokenizer,
        mode="colocate",
        gpu_memory_utilization=args.gpu_memory_utilization,
        max_model_length=2048,
        num_generations=2,
        max_new_tokens=64,
        temperature=1.0,
        top_p=1.0,
        logprob_source="vllm",
        weight_sync="tensor",
    )
    print("  ✓", engine.describe())

    # ① 生成契约
    prompts = [
        "中国的首都是哪里？",
        "水的化学式是什么？",
        "1+1 等于几？",
        "用一句话介绍 Python。",
    ]
    batch = engine.generate(prompts)
    n = 2
    group_ids = batch[F.GROUP_IDS].tolist()
    check(len(group_ids) == len(prompts) * n, f"B = {len(prompts)}×{n} = {len(group_ids)}")
    contiguous = all(
        group_ids[i * n:(i + 1) * n] == [i] * n for i in range(len(prompts))
    )
    check(contiguous, "组顺序契约：同一 prompt 的 n 条连续且 group_id 递增")
    check(F.ROLLOUT_LOGPROBS in batch.tensors, "vLLM 采样 logprob 落盘（logprob_source=vllm 生效）")
    lengths = batch[F.RESPONSE_MASK].sum(dim=1)
    check(int(lengths.min()) > 0, f"每条 completion 非空（最短 {int(lengths.min())} token）")
    check(engine.metrics().get("rollout/backend_tokens_per_s", 0) > 0,
          f"生成吞吐 {engine.metrics()['rollout/backend_tokens_per_s']:.0f} tok/s")

    # ② 权重同步：扰动 actor → sync_weights → 再生成不炸
    with torch.no_grad():
        for p in actor.parameters():
            p.add_(1e-3)
            break  # 只扰动一个参数，足够让 load_weights 走真实路径
    engine.sync_weights(actor)
    batch2 = engine.generate(prompts)
    check(len(batch2) == len(batch), "sync_weights 后生成正常（load_weights 路径通）")

    # ③ 睡眠唤醒纪律（vLLM 的 sleep/wake API 形态随版本漂移，两种签名都试）
    llm = engine.vllm_gen.llm
    llm.sleep(level=1)
    try:
        llm.wake_up(tags=["weights"])
        llm.wake_up(tags=["kv_cache"])
        print("  ✓ wake_up(tags=...) 可用（vLLM ≥ 0.7 风格）")
    except TypeError:
        llm.wake_up()
        print("  ✓ wake_up() 无 tags 可用（旧版签名）")
    batch3 = engine.generate(prompts)
    check(len(batch3) == len(batch), "sleep(level=1) → wake_up → 生成往返成功")

    # 记录显存余量，供判断生产配置的 gpu_memory_utilization 是否安全
    free_gb = torch.cuda.mem_get_info()[0] / 2**30
    print(f"  当前空闲显存：{free_gb:.1f} GB")


# =====================================================================
# Stage 4 — 端到端 GRPO train_step
# =====================================================================
@stage(4, "端到端 GRPO train_step")
def stage4(args) -> None:
    import torch
    from omegaconf import OmegaConf

    from core.config import load_config
    from core import interfaces as F
    from core.registry import register
    from core.base_scorer import Scorer
    from core.batch import Batch
    from engine.build import build_trainer

    # ---- 预检专用打分器：与内容无关但组内有方差，管线全通且不下载任何模型
    @register("scorer", "preflight_parity")
    class PreflightParityScorer(Scorer):
        """response 文本长度为奇数记 1，偶数记 0 —— 确定性、有方差、零依赖。"""

        def score(self, batch: Batch) -> Batch:
            texts = batch[F.RESPONSE_TEXTS]
            batch[F.REWARDS] = torch.tensor(
                [1.0 if len(t) % 2 else 0.0 for t in texts], dtype=torch.float32,
            )
            return batch

    cfg = load_config(ROOT / "configs" / "rl" / "grpo.yaml")
    rollout = OmegaConf.merge(OmegaConf.to_container(cfg.rollout), OmegaConf.create({
        "type": "vllm", "mode": "colocate",
        "num_generations": 4, "max_new_tokens": 64,
        "gpu_memory_utilization": args.gpu_memory_utilization,
        "max_model_length": 2048, "temperature": 1.0, "top_p": 1.0,
        "weight_sync": "tensor", "logprob_source": "vllm",
    }))
    cfg.model.name_or_path = args.model
    cfg.rollout = rollout
    cfg.reward.scorer.type = "preflight_parity"
    cfg.algorithm.mini_batch_size = 4  # = num_generations，整除性约束
    cfg.trainer.total_steps = 2

    print("  构建 GRPO trainer（rollout=vllm colocate, model=%s）……" % args.model)
    trainer = build_trainer(cfg)

    prompts = [
        "中国的首都是哪里？",
        "水的化学式是什么？",
        "1+1 等于几？",
        "用一句话介绍 Python。",
        "一年有几个月？",
        "光速大约是多少？",
        "负数乘负数等于什么？",
        "地球上最大的海洋是？",
    ]

    status_path = Path(args.status_file)
    status_path.parent.mkdir(parents=True, exist_ok=True)
    ratios = []
    for step in range(2):
        t0 = time.perf_counter()
        metrics = trainer.train_step(prompts)
        elapsed = time.perf_counter() - t0
        ratio_first = metrics.get("train/ratio_first")
        check(ratio_first is not None, f"step{step + 1} 产出 train/ratio_first 指标")
        ratios.append(ratio_first)
        check(abs(ratio_first - 1.0) < 0.05,
              f"step{step + 1} ratio_first = {ratio_first:.4f}（≈1，rollout/训练 logprob 对齐）")
        for key in ("loss/total", "loss/pg", "loss/policy_gradient"):
            if key in metrics:
                val = metrics[key]
                check(val == val and abs(val) < 1e6, f"{key} = {val:.4f}（有限）")
                break
        line = {
            "ts": time.strftime("%H:%M:%S"), "step": step + 1,
            "ratio_first": round(ratio_first, 4), "step_s": round(elapsed, 1),
            "loss": next((round(metrics[k], 4) for k in
                          ("loss/total", "loss/pg", "loss/policy_gradient") if k in metrics), None),
            "tok_per_s": round(metrics.get("rollout/backend_tokens_per_s", 0.0), 1),
            "phase": "done",
        }
        with status_path.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(line, ensure_ascii=False) + "\n")
        print(f"  心跳 → {status_path}：{json.dumps(line, ensure_ascii=False)}")

    # ★ 灵魂断言：step2 的 ratio_first 仍 ≈ 1 = sync_weights 真的生效
    check(abs(ratios[1] - 1.0) < 0.05,
          "★ step2 ratio_first ≈ 1：策略更新后的权重确实推给了 vLLM（sync 接线生效）")
    print(f"\n  心跳文件：{status_path}（watch_remote.py / 看门狗消费）")


# =====================================================================
def main() -> int:
    parser = argparse.ArgumentParser(description="云端预检：逐层点亮，第一处红灯就停")
    parser.add_argument("--stage", type=int, action="append", choices=[0, 1, 2, 3, 4],
                        help="只跑指定 stage（可多次）")
    parser.add_argument("--all", action="store_true", help="顺序跑全部 stage")
    parser.add_argument("--model", default="Qwen/Qwen2.5-0.5B-Instruct")
    parser.add_argument("--gpu-memory-utilization", type=float, default=0.25,
                        help="vLLM KV 池的显存占比；与训练同驻，宁小勿大")
    parser.add_argument("--status-file", default="runs/preflight_status.jsonl")
    args = parser.parse_args()

    if not args.all and not args.stage:
        parser.error("--all 或 --stage 至少给一个")

    order = [0, 1, 2, 3, 4] if args.all else sorted(set(args.stage))
    fns = {0: stage0, 1: stage1, 2: stage2, 3: stage3, 4: stage4}
    stopped = None
    for num in order:
        if not fns[num](args):
            stopped = num
            break

    print(f"\n{'=' * 62}\n预检汇总\n{'=' * 62}")
    print(f"{'Stage':<8}{'名称':<24}{'状态':<8}{'耗时':>8}  备注")
    for r in RESULTS:
        print(f"{r['stage']:<8}{r['name']:<24}{r['status']:<8}{r['seconds']:>7.1f}s  {r['error'][:60]}")
    if stopped is not None:
        print(f"\n结论：Stage {stopped} 失败，后续 stage 未执行。先修这里。")
        return 1
    print("\n结论：全部通过，管线可以走。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
