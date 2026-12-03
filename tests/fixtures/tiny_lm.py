"""一个纯 torch 的微型因果 LM，用来在**不依赖 transformers** 的前提下做端到端验证。

为什么不用「纯假模型」（返回常量张量的那种）
--------------------------------------------
假模型能证明「接口闭合、没有缺失依赖」，但**证明不了梯度正确性**。
而这类框架里最危险的 bug 恰恰是「梯度悄悄为零」：某个 loss term 误把 detached
张量当可微输入用，于是策略梯度项恒为 0，只剩 KL 项在下降，loss 曲线看起来完全
正常。这种 bug 只有在真实自动微分路径上才会暴露。

所以这里是一个真模型：真的有参数、真的走 autograd。只是极小（约 2 万参数），
CPU 上秒级跑完。

注意 dropout 必须为 0
---------------------
测试要断言 ``ratio == 1``（rollout 时的 logprob 与训练前向算出的完全一致）。
如果 dropout 开着，两次前向的输出会不同，ratio 就不等于 1 —— 那是 dropout 造成的
而非 bug。所以 fixture 里 dropout 恒为 0。
"""

from __future__ import annotations

import hashlib
from types import SimpleNamespace

import torch
from torch import nn

__all__ = ["TinyCausalLM", "encode_prompt"]


class TinyCausalLM(nn.Module):
    """极小的因果语言模型。接口与 HF 的 causal LM 对齐（返回带 ``logits`` 的对象）。

    ``logits`` 形状 ``[B, L, vocab_size]`` —— 与 HF 一致，于是
    ``gather_token_logprobs`` 这条唯一 shift 路径能被真实地验证。
    """

    def __init__(
        self,
        vocab_size: int = 64,
        d_model: int = 32,
        nhead: int = 2,
        n_layers: int = 1,
        max_positions: int = 256,
        dropout: float = 0.0,
    ) -> None:
        super().__init__()
        self.vocab_size = int(vocab_size)
        self.max_positions = int(max_positions)

        self.tok_emb = nn.Embedding(vocab_size, d_model)
        self.pos_emb = nn.Embedding(max_positions, d_model)
        layer = nn.TransformerEncoderLayer(
            d_model=d_model,
            nhead=nhead,
            dim_feedforward=d_model * 2,
            dropout=dropout,          # 必须为 0，见模块文档
            batch_first=True,
            norm_first=True,
        )
        self.encoder = nn.TransformerEncoder(
            layer, num_layers=n_layers, enable_nested_tensor=False
        )
        self.ln_f = nn.LayerNorm(d_model)
        self.lm_head = nn.Linear(d_model, vocab_size, bias=False)

    def forward(self, input_ids: torch.Tensor, attention_mask: torch.Tensor | None = None):
        batch, length = input_ids.shape
        if length > self.max_positions:
            raise ValueError(
                f"序列长度 {length} 超过 max_positions {self.max_positions}"
            )
        # position_ids 从 attention_mask 推导（与 HF generate 的做法一致）：
        # 左填充批量解码时，第 i 个真实 token 的位置 = 它前面真实 token 的个数，
        # 而不是它在张量里的下标。全 1 掩码时 cumsum-1 恰好等于 arange，
        # 所以不改变旧有行为。
        if attention_mask is None:
            positions = torch.arange(length, device=input_ids.device).unsqueeze(0)
        else:
            positions = (
                attention_mask.long().cumsum(-1) - 1
            ).clamp(min=0)
        hidden = self.tok_emb(input_ids) + self.pos_emb(positions)

        # 因果掩码：位置 i 只能看到 <= i
        causal = torch.triu(
            torch.ones(length, length, dtype=torch.bool, device=input_ids.device),
            diagonal=1,
        )
        pad_mask = None
        if attention_mask is not None:
            pad_mask = attention_mask == 0
            # 全 pad 的行会让 TransformerEncoder 产出 NaN。左 padding 下每行至少
            # 有一个真实 token，这里只是兜底。
            all_pad = pad_mask.all(dim=1)
            if all_pad.any():
                pad_mask = pad_mask.clone()
                pad_mask[all_pad, 0] = False

        hidden = self.encoder(hidden, mask=causal, src_key_padding_mask=pad_mask)
        hidden = self.ln_f(hidden)

        if attention_mask is not None:
            # 被 padding 的**查询**位置在 softmax 里面对的键全是 -inf，
            # 算出来是 NaN。真实的 HF 模型在这些位置给的是有限值（无意义的
            # 值，但有限），这里的差别会变成实打实的假失败：
            # ``masked_mean`` 是 ``(tensor * mask).sum()``，而 **0 * NaN 仍是
            # NaN** —— 一个 padding 位置就能把整条损失变成 NaN。
            #
            # 所以必须**换掉**这些位置，而不是把它们乘 0。
            hidden = torch.where(
                attention_mask.unsqueeze(-1).bool(), hidden, torch.zeros_like(hidden)
            )

        return SimpleNamespace(logits=self.lm_head(hidden))


def encode_prompt(text: str, vocab_size: int, length: int) -> list[int]:
    """把字符串确定性地编码成 token id。

    用 sha256 而不是内置 ``hash()`` —— 后者有进程级随机盐，跨进程不稳定，
    会让「同一次实验重跑结果一致」这个基本要求失效。
    """
    digest = hashlib.sha256(text.encode("utf-8")).digest()
    return [digest[(i * 3) % len(digest)] % vocab_size for i in range(length)]
