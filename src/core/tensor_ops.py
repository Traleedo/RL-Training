from __future__ import annotations

import torch

__all__ = ["gather_token_logprobs", "masked_mean", "masked_sum", "broadcast_sequence_to_tokens"]


def gather_token_logprobs(
    logits: torch.Tensor,
    input_ids: torch.Tensor,
) -> torch.Tensor:
    if logits.dim() != 3:
        raise ValueError(f"logits 应为 [B, L, V]，收到 {tuple(logits.shape)}")
    if input_ids.shape != logits.shape[:2]:
        raise ValueError(
            f"input_ids {tuple(input_ids.shape)} 与 logits 的前两维 "
            f"{tuple(logits.shape[:2])} 不一致"
        )

    # logits[:, :-1] 预测 input_ids[:, 1:]
    shifted_logits = logits[:, :-1, :]                  # [B, L-1, V]
    shifted_labels = input_ids[:, 1:].unsqueeze(-1)     # [B, L-1, 1]

    # 旧实现 ``torch.log_softmax(shifted_logits.float())`` 会物化 [B, L-1, V]
    # 的 fp32 大张量（152k 词表 × 3k 序列 ≈ 15 GiB），且带梯度时整段被
    # autograd 保留到 backward —— 这是 24/40GB 卡在 reference / E 相位 OOM
    # 的元凶。改成 gather + logsumexp 的恒等式：
    #     logp(target) = logit(target) - logsumexp(logits)
    # logsumexp 的 backward 只保存输入（logits 的切片视图，不新增存储）和
    # [B, L-1] 的小输出；CUDA 归约内部以 fp32 累加（ATen acc_type），数值
    # 与旧实现的差别只在最后输出本来就有的 bf16 量化上。
    gathered = shifted_logits.gather(-1, shifted_labels).squeeze(-1)  # [B, L-1]
    lse = torch.logsumexp(shifted_logits, dim=-1)                     # [B, L-1]
    # 减法在小张量上以 fp32 做（gathered/lse 各自只有 bf16 精度，减法不再
    # 额外损精度），再落回与 input_ids 对齐的 [B, L]。
    token_logprobs = gathered.float() - lse.float()

    # 右侧补一位，保持与 input_ids 位置对齐
    out = torch.zeros(
        input_ids.shape, dtype=token_logprobs.dtype, device=token_logprobs.device
    )
    out[:, 1:] = token_logprobs
    return out.to(logits.dtype)


def masked_mean(
    tensor: torch.Tensor,
    mask: torch.Tensor,
    eps: float = 1e-8,
    dim: int | None = None,
) -> torch.Tensor:
    mask = mask.to(tensor.dtype)
    if dim is None:
        return (tensor * mask).sum() / (mask.sum() + eps)
    return (tensor * mask).sum(dim=dim) / (mask.sum(dim=dim) + eps)


def masked_sum(
    tensor: torch.Tensor,
    mask: torch.Tensor,
    dim: int | None = None,
) -> torch.Tensor:
    if dim is None:
        return (tensor * mask.to(tensor.dtype)).sum()
    return (tensor * mask.to(tensor.dtype)).sum(dim=dim)


def broadcast_sequence_to_tokens(
    values: torch.Tensor,
    response_mask: torch.Tensor,
) -> torch.Tensor:
    if values.dim() != 1:
        raise ValueError(f"values 应为 [B]，收到 {tuple(values.shape)}")
    if values.shape[0] != response_mask.shape[0]:
        raise ValueError(
            f"values 的 batch 维 {values.shape[0]} 与 response_mask 的 "
            f"{response_mask.shape[0]} 不一致"
        )
    return values.unsqueeze(-1) * response_mask.to(values.dtype)
