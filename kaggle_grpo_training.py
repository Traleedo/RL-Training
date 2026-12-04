#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
GRPO Training on Kaggle
Model: Qwen3-0.6B
Reward Model: Skywork-Reward
Dataset: UltraFeedback
"""

import os
import torch
from dataclasses import dataclass, field
from typing import Optional

from transformers import AutoTokenizer, AutoModelForCausalLM, AutoModelForSequenceClassification, HfArgumentParser
from trl import GRPOConfig, GRPOTrainer
from datasets import load_dataset

# ============== 配置参数 ==============
@dataclass
class ScriptArguments:
    model_name_or_path: str = field(
        default="/kaggle/input/qwen3-0.6b",  # Kaggle 模型路径
        metadata={"help": "Path to the model or model name"}
    )
    reward_model_name_or_path: str = field(
        default="/kaggle/input/skywork-reward-qwen3-8b",  # Kaggle 模型路径
        metadata={"help": "Path to the reward model"}
    )
    dataset_name: str = field(
        default="openbmb/UltraFeedback",
        metadata={"help": "Name of the dataset"}
    )
    output_dir: str = field(
        default="./output",
        metadata={"help": "Output directory"}
    )
    num_train_epochs: int = field(default=3)
    per_device_train_batch_size: int = field(default=4)
    gradient_accumulation_steps: int = field(default=4)
    learning_rate: float = field(default=5e-7)
    max_prompt_length: int = field(default=512)
    max_completion_length: int = field(default=512)
    num_generations: int = field(default=8)  # GRPO: 每个 prompt 生成的回复数
    beta: float = field(default=0.1)  # KL 惩罚系数
    use_lora: bool = field(default=True)
    lora_r: int = field(default=16)
    lora_alpha: int = field(default=32)

# ============== Reward Function ==============
class RewardModel:
    def __init__(self, model_path: str, device: str = "cuda"):
        self.device = device
        self.tokenizer = AutoTokenizer.from_pretrained(model_path, trust_remote_code=True)
        self.model = AutoModelForSequenceClassification.from_pretrained(
            model_path,
            trust_remote_code=True,
            torch_dtype=torch.bfloat16,
            num_labels=1
        ).to(device)
        self.model.eval()
        
    def __call__(self, prompts: list[str], completions: list[str]) -> list[float]:
        """计算 reward scores"""
        texts = [p + c for p, c in zip(prompts, completions)]
        inputs = self.tokenizer(
            texts,
            return_tensors="pt",
            padding=True,
            truncation=True,
            max_length=2048
        ).to(self.device)
        
        with torch.no_grad():
            outputs = self.model(**inputs)
            rewards = outputs.logits.squeeze(-1).cpu().float().tolist()
        
        return rewards

# ============== 主训练流程 ==============
def main():
    parser = HfArgumentParser(ScriptArguments)
    args = parser.parse_args_into_dataclasses()[0]
    
    # 创建输出目录
    os.makedirs(args.output_dir, exist_ok=True)
    
    # 设置设备
    device = "cuda" if torch.cuda.is_available() else "cpu"
    print(f"Using device: {device}")
    print(f"GPU: {torch.cuda.get_device_name(0) if torch.cuda.is_available() else 'N/A'}")
    
    # 加载 Reward Model
    print("Loading reward model...")
    reward_model = RewardModel(args.reward_model_name_or_path, device)
    
    # 加载 tokenizer
    print("Loading tokenizer...")
    tokenizer = AutoTokenizer.from_pretrained(
        args.model_name_or_path,
        trust_remote_code=True,
        padding_side="left"
    )
    tokenizer.pad_token = tokenizer.eos_token
    
    # 加载模型
    print("Loading model...")
    if args.use_lora:
        from peft import LoraConfig
        
        lora_config = LoraConfig(
            r=args.lora_r,
            lora_alpha=args.lora_alpha,
            lora_dropout=0.05,
            bias="none",
            task_type="CAUSAL_LM",
            target_modules=["q_proj", "v_proj", "k_proj", "o_proj"]
        )
        
        model = AutoModelForCausalLM.from_pretrained(
            args.model_name_or_path,
            trust_remote_code=True,
            torch_dtype=torch.bfloat16,
            attn_implementation="flash_attention_2" if torch.cuda.get_device_capability()[0] >= 8 else None,
        )
        model = model.to(device)
        
        # 应用 LoRA
        from peft import get_peft_model
        model = get_peft_model(model, lora_config)
        model.print_trainable_parameters()
    else:
        model = AutoModelForCausalLM.from_pretrained(
            args.model_name_or_path,
            trust_remote_code=True,
            torch_dtype=torch.bfloat16,
        ).to(device)
    
    # 加载数据集
    print("Loading dataset...")
    dataset = load_dataset(args.dataset_name, split="train[:10000]")  # 先用 10k 样本
    
    def prepare_dataset(examples):
        """准备 prompts"""
        prompts = []
        for instruction in examples["instruction"]:
            # 使用 Qwen3 chat template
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
    
    dataset = dataset.map(
        prepare_dataset,
        batched=True,
        remove_columns=dataset.column_names,
        num_proc=4
    )
    
    # 过滤超长 prompt
    dataset = dataset.filter(
        lambda x: len(tokenizer(x["prompt"])["input_ids"]) <= args.max_prompt_length
    )
    
    print(f"Dataset size after filtering: {len(dataset)}")
    
    # GRPO 配置
    training_args = GRPOConfig(
        output_dir=args.output_dir,
        num_train_epochs=args.num_train_epochs,
        per_device_train_batch_size=args.per_device_train_batch_size,
        gradient_accumulation_steps=args.gradient_accumulation_steps,
        learning_rate=args.learning_rate,
        weight_decay=0.01,
        max_prompt_length=args.max_prompt_length,
        max_completion_length=args.max_completion_length,
        num_generations=args.num_generations,
        beta=args.beta,
        logging_steps=10,
        save_steps=100,
        save_total_limit=3,
        bf16=True,
        gradient_checkpointing=True,
        optim="adamw_torch_fused",
        report_to="swanlab",  # 或 "tensorboard"
        remove_unused_columns=False,
    )
    
    # 定义 reward function
    def reward_function(completions, prompts=None, **kwargs):
        """GRPO reward function"""
        rewards = reward_model(prompts, completions)
        return rewards
    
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
    print("Starting training...")
    trainer.train()
    
    # 保存模型
    print("Saving model...")
    final_output_dir = os.path.join(args.output_dir, "final")
    trainer.save_model(final_output_dir)
    tokenizer.save_pretrained(final_output_dir)
    
    # 保存训练状态
    trainer.save_state()
    
    print(f"Training completed! Model saved to {final_output_dir}")

if __name__ == "__main__":
    main()
