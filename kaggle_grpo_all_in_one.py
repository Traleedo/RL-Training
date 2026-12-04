# Kaggle GRPO 训练 - 直接粘贴版本
# 将以下所有代码复制到一个 Kaggle Notebook 的 cell 中运行

# ============== 第一步:安装依赖 ==============
!pip install -q transformers trl datasets accelerate peft swanlab

# ============== 第二步:下载模型 ==============
import os
from huggingface_hub import snapshot_download

print("Downloading Qwen3-0.6B...")
model_dir = "./qwen3-0.6b"
if not os.path.exists(model_dir):
    snapshot_download(
        repo_id="Qwen/Qwen3-0.6B",
        local_dir=model_dir,
        ignore_patterns=["*.md", "*.txt"]
    )
print(f"Model downloaded to {model_dir}")

print("Downloading Skywork Reward Model...")
reward_model_dir = "./skywork-reward"
if not os.path.exists(reward_model_dir):
    # 尝试多个可能的 Skywork reward model 名称
    try:
        snapshot_download(
            repo_id="Skywork/Skywork-Reward-Qwen3-8B",
            local_dir=reward_model_dir,
            ignore_patterns=["*.md", "*.txt"]
        )
    except:
        try:
            snapshot_download(
                repo_id="Skywork/Skywork-Reward-Llama3.1-8B",
                local_dir=reward_model_dir,
                ignore_patterns=["*.md", "*.txt"]
            )
        except:
            print("Please manually specify the Skywork reward model path")
            
print(f"Reward model downloaded to {reward_model_dir}")

# ============== 第三步:训练代码 ==============
import torch
from dataclasses import dataclass, field
from transformers import AutoTokenizer, AutoModelForCausalLM, AutoModelForSequenceClassification
from trl import GRPOConfig, GRPOTrainer
from datasets import load_dataset
from peft import LoraConfig, get_peft_model

# 配置
MODEL_PATH = "./qwen3-0.6b"
REWARD_MODEL_PATH = "./skywork-reward"
OUTPUT_DIR = "./output"
USE_LORA = True

print(f"Using device: {torch.cuda.get_device_name(0) if torch.cuda.is_available() else 'CPU'}")

# 加载 Reward Model
print("Loading reward model...")
reward_tokenizer = AutoTokenizer.from_pretrained(REWARD_MODEL_PATH, trust_remote_code=True)
reward_model = AutoModelForSequenceClassification.from_pretrained(
    REWARD_MODEL_PATH,
    trust_remote_code=True,
    torch_dtype=torch.bfloat16,
    num_labels=1
).to("cuda" if torch.cuda.is_available() else "cpu")
reward_model.eval()

# 加载主模型
print("Loading main model...")
tokenizer = AutoTokenizer.from_pretrained(MODEL_PATH, trust_remote_code=True, padding_side="left")
tokenizer.pad_token = tokenizer.eos_token

if USE_LORA:
    lora_config = LoraConfig(
        r=16,
        lora_alpha=32,
        lora_dropout=0.05,
        bias="none",
        task_type="CAUSAL_LM",
        target_modules=["q_proj", "v_proj", "k_proj", "o_proj"]
    )
    
    model = AutoModelForCausalLM.from_pretrained(
        MODEL_PATH,
        trust_remote_code=True,
        torch_dtype=torch.bfloat16,
    )
    model = get_peft_model(model, lora_config)
    model.print_trainable_parameters()
else:
    model = AutoModelForCausalLM.from_pretrained(
        MODEL_PATH,
        trust_remote_code=True,
        torch_dtype=torch.bfloat16,
    )

model = model.to("cuda" if torch.cuda.is_available() else "cpu")

# 加载数据集
print("Loading UltraFeedback dataset...")
dataset = load_dataset("openbmb/UltraFeedback", split="train[:10000]")

def prepare_dataset(examples):
    prompts = []
    for instruction in examples["instruction"]:
        messages = [
            {"role": "system", "content": "You are a helpful assistant."},
            {"role": "user", "content": instruction}
        ]
        prompt = tokenizer.apply_chat_template(
            messages,
            tokenize=False,
            add_generation_prompt=True
        )
        prompts.append(prompt)
    return {"prompt": prompts}

dataset = dataset.map(prepare_dataset, batched=True, remove_columns=dataset.column_names, num_proc=4)
dataset = dataset.filter(lambda x: len(tokenizer(x["prompt"])["input_ids"]) <= 512)
print(f"Dataset size after filtering: {len(dataset)}")

# 定义 reward function
def reward_function(completions, prompts=None, **kwargs):
    texts = [p + c for p, c in zip(prompts, completions)]
    inputs = reward_tokenizer(
        texts,
        return_tensors="pt",
        padding=True,
        truncation=True,
        max_length=2048
    ).to(reward_model.device)
    
    with torch.no_grad():
        outputs = reward_model(**inputs)
        rewards = outputs.logits.squeeze(-1).cpu().float().tolist()
    
    return rewards

# GRPO 配置
training_args = GRPOConfig(
    output_dir=OUTPUT_DIR,
    num_train_epochs=3,
    per_device_train_batch_size=4,
    gradient_accumulation_steps=4,
    learning_rate=5e-7,
    weight_decay=0.01,
    max_prompt_length=512,
    max_completion_length=512,
    num_generations=8,
    beta=0.1,
    logging_steps=10,
    save_steps=100,
    save_total_limit=3,
    bf16=True,
    gradient_checkpointing=True,
    optim="adamw_torch_fused",
    report_to="none",
    remove_unused_columns=False,
)

# 创建 trainer
print("Creating GRPO trainer...")
trainer = GRPOTrainer(
    model=model,
    reward_funcs=reward_function,
    args=training_args,
    train_dataset=dataset,
    processing_class=tokenizer,
)

# 开始训练
print("Starting GRPO training...")
trainer.train()

# 保存模型
final_output_dir = os.path.join(OUTPUT_DIR, "final")
trainer.save_model(final_output_dir)
tokenizer.save_pretrained(final_output_dir)

print(f"\n✅ Training completed! Model saved to {final_output_dir}")
print(f"Total training time: {trainer.state.log_history[-1].get('train_runtime', 'N/A')}s")

# ============== 第四步:压缩模型供下载 ==============
print("\nCompressing model for download...")
!zip -r grpo-trained-model.zip ./output/final
print("✅ Model compressed! Download 'grpo-trained-model.zip' from the Output panel.")
