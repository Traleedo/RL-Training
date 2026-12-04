# Kaggle GRPO 训练完整指南

## 第一步:在 Kaggle 准备模型数据

### 1.1 下载并上传 Qwen3-0.6B

在你的本地机器或 Kaggle notebook 中执行:

```python
from huggingface_hub import snapshot_download

# 下载 Qwen3-0.6B
model_id = "Qwen/Qwen3-0.6B"
local_dir = "./qwen3-0.6b"
snapshot_download(repo_id=model_id, local_dir=local_dir)

# 然后压缩上传到 Kaggle Datasets
# 或者直接在 Kaggle notebook 中添加模型作为 input
```

**更快的方法**: 在 Kaggle 上直接搜索这些模型,很多人已经上传了:
- 搜索: `Qwen3-0.6B`
- 搜索: `Skywork-Reward-Qwen3-8B` 或 `Skywork-Reward-Llama3`

### 1.2 在 Notebook 中添加模型

1. 创建新的 Kaggle Notebook
2. 右侧面板点击 "Add Input"
3. 搜索并添加:
   - `qwen3-0.6b` (或类似名称)
   - `skywork-reward-qwen3-8b` (或其他 Skywork reward model)

添加后,模型会在 `/kaggle/input/` 目录下,路径类似:
- `/kaggle/input/qwen3-0.6b`
- `/kaggle/input/skywork-reward-qwen3-8b`

## 第二步:安装依赖

在 Notebook 的第一个 cell 运行:

```bash
!pip install -q transformers trl datasets accelerate peft
!pip install -q flash-attn --no-build-isolation  # 可选,加速注意力计算
!pip install -q swanlab  # 可选,用于监控

# 登录 swanlab (如果使用)
!swanlab login YOUR_SWANLAB_API_KEY
```

## 第三步:运行训练

### 方式 A: 直接在 Notebook 中运行

将 `kaggle_grpo_training.py` 的内容复制到 notebook cells 中,修改模型路径后运行。

### 方式 B: 上传脚本运行

```bash
# 上传 kaggle_grpo_training.py 到 notebook
!python kaggle_grpo_training.py \
    --model_name_or_path /kaggle/input/qwen3-0.6b \
    --reward_model_name_or_path /kaggle/input/skywork-reward-qwen3-8b \
    --dataset_name openbmb/UltraFeedback \
    --output_dir ./output \
    --num_train_epochs 3 \
    --per_device_train_batch_size 4 \
    --learning_rate 5e-7 \
    --num_generations 8 \
    --use_lora True
```

## 第四步:调整路径

**重要**: 你需要根据实际添加的模型名称修改路径。

在 notebook 中运行以下命令查看实际路径:

```bash
!ls /kaggle/input/
```

然后修改脚本中的:
```python
model_name_or_path: str = "/kaggle/input/你的模型实际路径"
reward_model_name_or_path: str = "/kaggle/input/你的reward模型实际路径"
```

## 显存需求参考

| 配置 | 显存需求 | 适用 GPU |
|------|---------|---------|
| Qwen3-0.6B + LoRA | ~16GB | T4 (16GB), P100 (16GB) |
| Qwen3-0.6B full | ~24GB | A100 (40GB), V100 (32GB) |
| Skywork-Reward-8B | ~16GB (单独加载) | 与主模型共享显存 |

Kaggle 免费提供的 GPU:
- **T4 x2** (16GB each) - 适合 LoRA 训练
- **P100** (16GB) - 适合 LoRA 训练
- **A100** (40GB) - 需要 Kaggle Pro,可以 full fine-tune

## 常见问题

### 1. 找不到模型路径
```bash
# 查看可用的输入目录
!ls -la /kaggle/input/
```

### 2. 显存不足 (OOM)
解决方法:
- 减小 `per_device_train_batch_size` 到 2 或 1
- 增加 `gradient_accumulation_steps` 保持有效 batch size
- 确保 `use_lora=True`
- 减小 `num_generations` 到 4

### 3. Reward Model 加载失败
Skywork Reward Model 可能的名称:
- `Skywork-Reward-Qwen3-8B`
- `Skywork-Reward-Llama3.1-8B`
- `Skywork-Critic-Llama3.1-8B`

在 Kaggle 搜索 `Skywork Reward` 查看可用版本。

### 4. 数据集下载慢
可以预先下载并上传到 Kaggle:
```python
from datasets import load_dataset
dataset = load_dataset("openbmb/UltraFeedback", split="train")
dataset.save_to_disk("./ultrafeedback")
# 压缩上传到 Kaggle Datasets
```

## 监控训练

```python
# 在 notebook 中实时监控
!nvidia-smi -l 1

# 查看 swanlab 日志
# 访问 https://swanlab.cn 查看训练曲线
```

## 训练完成后

```python
# 下载模型
from shutil import make_archive
make_archive('grpo-model', 'zip', './output/final')

# 然后从 Kaggle Output 下载 grpo-model.zip
```

## 推荐的 Skywork Reward Models

在 Kaggle 上常见的:
1. **Skywork-Reward-Qwen3-8B** - 基于 Qwen3,与你的主模型同系列
2. **Skywork-Reward-Llama3.1-8B** - 基于 Llama3.1,通用性强
3. **Skywork-Critic-Llama3.1-8B** - 批评模型,可提供细粒度反馈

建议优先尝试 `Skywork-Reward-Qwen3-8B`,与 Qwen3-0.6B 的 tokenizer 兼容性更好。
