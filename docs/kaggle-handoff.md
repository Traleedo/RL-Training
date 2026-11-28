# Kaggle 操作手册（交接版）

> 给「另一个会话来跑 Kaggle 实验」用。自包含，不需要先前对话。
> 本仓库里所有和 Kaggle 相关的东西都在 `.kaggle_work/`，该目录已 gitignore，属于本机工作区。

---

## 0. 三十秒自检

先确认认证是通的，再往下做：

```bash
kaggle kernels list --user lnxzqm --page-size 3
```

- 有输出 → 认证正常，继续。
- `401` / `403` → `C:\Users\1\.kaggle\kaggle.json` 里的 `key` 失效，去 Kaggle 账号页重新生成。
- `command not found` → CLI 在 `C:\Users\1\AppData\Local\Programs\Python\Python310\Scripts\kaggle`。

**账号**：`lnxzqm`（`kaggle.json` 里的 `username` 字段）。本机 CLI 版本 `1.7.4.5`。

> ⚠️ 仓库里 `.kaggle_work/build_sglang_notebook.py` 生成的 metadata 硬编码了 `traleeui/` 前缀，和当前账号 `lnxzqm` **不一致**。push 前务必改掉，否则推不上去。已经在 `push_sglang/kernel-metadata.json` 里手动修正过。

---

## 1. 一个 push 的最小完整流程

Kaggle CLI 的本质：**把一个文件夹推上去，当 notebook 跑，跑完把 `/kaggle/working` 拉下来。**
文件夹里必须有两样东西：`kernel-metadata.json` + metadata 里 `code_file` 指向的 `.ipynb`。

```bash
cd /d/work/RL-Training

mkdir -p .kaggle_work/push_demo
cp 你的notebook.ipynb .kaggle_work/push_demo/

cat > .kaggle_work/push_demo/kernel-metadata.json <<'EOF'
{
  "id": "lnxzqm/demo-run",
  "title": "demo-run",
  "code_file": "你的notebook.ipynb",
  "language": "python",
  "kernel_type": "notebook",
  "is_private": true,
  "enable_gpu": true,
  "enable_tpu": false,
  "enable_internet": true,
  "keywords": [],
  "dataset_sources": [],
  "kernel_sources": [],
  "competition_sources": [],
  "model_sources": [],
  "docker_image": "",
  "machine_shape": "NvidiaTeslaT4"
}
EOF

kaggle kernels push -p .kaggle_work/push_demo
```

成功的判据：输出里带 `Kernel version N successfully pushed`。

然后轮询到终态，再拉产物：

```bash
python .kaggle_work/poll_kernel.py lnxzqm/demo-run .kaggle_work/out_demo
```

`poll_kernel.py` 每 45 秒查一次，最长 50 分钟，`COMPLETE` 时自动把 output 下到第二个参数指定的目录。
产物里会有一个 `<slug>.log`，就是完整运行日志——**先看这个**，比在网页上翻快。

---

## 2. metadata 里真正要紧的六个字段

| 字段 | 怎么填 | 填错的后果 |
|---|---|---|
| `id` | `lnxzqm/<slug>` | **前缀必须是 kaggle.json 的 username**。写错推不上去，或推成别人的 kernel |
| `machine_shape` | `"NvidiaTeslaT4"` | **这是唯一能开 GPU 的开关**。写 `"None"` 或 `""` 就是纯 CPU，`torch.cuda.is_available()` 为 False |
| `enable_gpu` | `true` | 和上一行要一起给，单给 `enable_gpu` 不一定生效 |
| `enable_internet` | `true` | `false` 时 notebook 里 pip install、下 HF 模型全部失败 |
| `code_file` | 同目录下的文件名 | 路径写错 → push 直接报错 |
| `model_sources` | `owner/model/framework/variation/version`，如 `qwen-lm/qwen-3/transformers/0.6b/1` | — |
| `dataset_sources` | `owner/slug`，如 `sarankornp/skywork-0-6b` | — |

挂载点规则：`dataset_sources` 里的 `a/b` → `/kaggle/input/b`；`model_sources` 里的那个五段式 → `/kaggle/input/<model-slug>`。**只读**，写东西去 `/kaggle/working`。

### 关于 `--accelerator`

网上教程会说 `kaggle kernels push -p dir --accelerator NvidiaTeslaT4`，但**本机 1.7.4.5 没有这个参数**（`kaggle kernels push --help` 只有 `-p` / `-t`）。

```bash
kaggle kernels push --help | grep -i acceler   # 没有输出就说明只认 metadata
```

所以规矩是：**永远把 `machine_shape` 写进 metadata**，命令行参数有就当补充，没有也不影响。

---

## 3. 硬件现实（决定能做什么，不能做什么）

| 项 | 情况 |
|---|---|
| 免费 GPU | 只有 **T4 x2**。P100 已于 2026-09-15 退役；L4 只对特定竞赛开放 |
| T4x2 | 是**两张独立的 16 GB 卡**，不是 32 GB。要合并得自己上 FSDP / device_map |
| T4 架构 | **sm75（Turing）** |
| 会话时长 | GPU 12 小时；闲置 20 分钟断开 |
| 磁盘 | `/kaggle/working` 20 GB，超了会清 |
| 额度 | 约每周 30 小时 GPU，以账号设置为准；超了排队或拒绝 |
| 每次 push | **从头重新执行整个 notebook**，没有增量、没有断点续跑 |

### sm75 这个限制比想象中硬

T4 是 Turing，不是 Ampere。以下全部**用不了**：

- `bf16` —— 需要 sm80+。T4 只能 `fp16`。`TrainingArguments(bf16=True)` 会报错或退化成极慢
- `flash-attn` 2.x —— 需要 sm80+
- `sglang` / `vllm` 的新版 kernel —— `sgl_kernel` 的预编译产物按 sm90/sm100 发布，T4 上 `dlopen` 失败，典型报错 `undefined symbol: _ZN3c104cuda29c10_cuda_check...`

**结论**：想在 Kaggle 上验证「需要 sm80+ 的推理引擎」，这条路是死的，不用浪费时间试。T4 适合的是普通 PyTorch 训练 / LoRA / TRL 这类纯 CUDA 算子。

---

## 4. 踩过的坑，对照报错查

| # | 现象 | 原因 | 处置 |
|---|---|---|---|
| K1 | notebook 里 `torch.cuda.is_available()` 为 False，但 `enable_gpu: true` | `machine_shape` 是 `"None"` | 改成 `"NvidiaTeslaT4"` 重新 push |
| K2 | push 报 403 / 找不到 kernel | `id` 前缀 ≠ `kaggle.json` 的 username | 前缀改成 `lnxzqm` |
| K3 | `undefined symbol: _ZN3c104cuda...` 或 `no kernel image is available` | sm75 跑 sm80+ 的预编译产物 | 换掉这个依赖，别硬修 |
| K4 | `No module named 'tvm_ffi'`（顶层 import 时查不到） | 依赖藏在子模块里，补装循环没覆盖到 | 循环下探到 `sglang.srt.entrypoints.engine` 这类叶子模块再 import |
| K5 | pip install 全超时 | `enable_internet: false` | 改 metadata 重新 push |
| K6 | 升级了 torch 但 `import torch` 还是老版本 | 内核里已经 import 过，模块被缓存 | pip 装完**重启内核**再 import |
| K7 | 跑到一半被掐 | 12 小时上限 / 闲置 20 分钟 | 长任务分段，中间往 `/kaggle/working` 存 checkpoint |
| K8 | `kaggle kernels output` 拉不到东西 | run 还没到终态 | 先 `kaggle kernels status lnxzqm/<slug>` 等 `COMPLETE` |
| K9 | 本地能跑、Kaggle 报 OOM | T4 单卡 16 GB，且 fp32/fp16 显存算法不同 | 降 batch、开 gradient checkpointing、LoRA |

---

## 5. 本仓库已有的可复用件

| 文件 | 用途 |
|---|---|
| `.kaggle_work/build_sglang_notebook.py` | 把 `src/` `configs/` `scripts/` 打 zip → base64 嵌进 notebook 单元格，生成 `.ipynb` + metadata。**改代码后重跑它，不要手改 ipynb** |
| `.kaggle_work/poll_kernel.py` | 轮询 + 自动拉产物。`python poll_kernel.py <user/slug> <out_dir>` |
| `.kaggle_work/push_sglang/` | 上一次实际推的目录，可直接当模板复制 |
| `kaggle_grpo_training.py` / `kaggle_grpo_all_in_one.py` | 早期单文件训练脚本，可参考模型路径与参数 |
| `KAGGLE_SETUP_GUIDE.md` | 更早的、偏概念性的说明（部分内容已过时，以本文件为准） |

`build_sglang_notebook.py` 里有个值得注意的实现细节：它用**按首行缩进剥离**代替 `textwrap.dedent`，因为 notebook 单元格里的代码块缩进不规整时 `dedent` 会把内容切坏。

---

## 6. 可以直接粘给另一个会话的启动说明

```
我在 D:/work/RL-Training 这个项目上用 Kaggle 跑实验。请先读 docs/kaggle-handoff.md，
按里面的约定操作，不要自己另发明流程。要点：

1. Kaggle 账号是 lnxzqm，CLI 已认证，kaggle.json 在 C:\Users\1\.kaggle\kaggle.json
2. 推 notebook 用 kaggle kernels push -p <目录>，目录里必须有 kernel-metadata.json；
   id 的前缀必须是 lnxzqm，machine_shape 必须写 "NvidiaTeslaT4"（写 None 就是 CPU）
3. 本机 CLI 1.7.4.5 不支持 --accelerator，只认 metadata
4. 轮询用 .kaggle_work/poll_kernel.py <user/slug> <out_dir>，跑完先看 out_dir 里的 .log
5. 免费只有 T4x2（sm75），bf16 / flash-attn2 / sglang 新 kernel 都用不了，别在这上面耗
6. 每次 push 都是整个 notebook 从头跑一遍，12 小时上限
7. 需要改 notebook 内容时改生成脚本再重跑，不要手改 .ipynb
```
