from __future__ import annotations

from dataclasses import dataclass,field
from typing import Any, Protocol, Sequence
import time
import torch
from models.rollout_common import sampled_token_logprobs
from core.tensor_ops import gather_token_logprobs



__all__ = [
    "TurnSample",
    "TurnBackend",
    "HFTurnBackend",
    "VllmTurnBackend"
]


@dataclass(frozen=True)
class TurnSample:
    token_ids: list[int] = field(default_factory=list)
    text: str = ""
    token_logprobs: list[float] | None = None


class TurnBackend(Protocol):
    """一轮生成。刻意做成 Protocol：假后端不必继承生产代码。"""
    name: str

    def generate_turn(
        self,
        prompt_ids: Sequence[int],
        *,
        max_new_tokens: int,
        temperature: float,
        top_p: float,
    ) -> TurnSample:
        pass

class HFTurnBackend:
    name = "hf-turn"

    def __init__(
        self,
        model: Any,
        tokenizer: Any,
        *,
        do_sample: bool = True,
        profile: bool = False,
    ) -> None:
        self._model = model
        self._tokenizer = tokenizer
        self._do_sample = bool(do_sample)
        self.profile = bool(profile)
        self.timings: list[dict[str, float]] = []

    def generate_turn(
        self,
        prompt_ids: Sequence[int],
        *,
        max_new_tokens: int,
        temperature: float,
        top_p: float,
    ) -> TurnSample:
        return self.generate_turn_batch(
            [list(prompt_ids)],
            max_new_tokens=max_new_tokens,
            temperature=temperature,
            top_p=top_p,
        )[0]

    def generate_turn_batch(
        self,
        batch_prompt_ids: Sequence[Sequence[int]],
        *,
        max_new_tokens: int,
        temperature: float,
        top_p: float,
    ) -> list[TurnSample]:
        if not batch_prompt_ids:
            return []
        model = self._model
        if hasattr(model, "module"):
            model = model.module

        device = next(model.parameters()).device
        lens = [len(p) for p in batch_prompt_ids]
        if min(lens) == 0:
            raise ValueError("generate_turn_batch 收到空的 prompt_ids")
        batch_size = len(batch_prompt_ids)
        pad_len = max(lens)
        pad_id = self._tokenizer.pad_token_id
        if pad_id is None:
            pad_id = self._tokenizer.eos_token_id
        eos_id = self._tokenizer.eos_token_id

        # ---- 1. 左填充 + 批量生成 --------------------------------------
        input_ids = torch.full(
            (batch_size, pad_len), int(pad_id), dtype=torch.long, device=device
        )
        attention_mask = torch.zeros(
            (batch_size, pad_len), dtype=torch.long, device=device
        )
        for i, (ids, length) in enumerate(zip(batch_prompt_ids, lens)):
            input_ids[i, pad_len - length:] = torch.as_tensor(
                list(ids), dtype=torch.long, device=device
            )
            attention_mask[i, pad_len - length:] = 1

        t0 = time.perf_counter()
        with torch.no_grad():
            seqs = model.generate(
                input_ids=input_ids,
                attention_mask=attention_mask,
                max_new_tokens=int(max_new_tokens),
                do_sample=bool(self._do_sample and temperature > 0),
                temperature=max(float(temperature), 1e-5),
                top_p=float(top_p),
                pad_token_id=pad_id,
                eos_token_id=eos_id,
            )
        t_gen = time.perf_counter()

        # ---- 2. 逐行取生成段 -------------------------------------------
        gen_rows: list[list[int]] = []
        for i in range(batch_size):
            row = _trim_at_eos(seqs[i, pad_len:], eos_id)
            gen_rows.append([int(t) for t in row])

        texts = [
            (
                self._tokenizer.decode(
                    torch.as_tensor(row), skip_special_tokens=True
                )
                if row
                else ""
            )
            for row in gen_rows
        ]

        # ---- 3. 右填充批量重算 logprob ----------------------------------
        logprob_rows: list[list[float] | None] = [None] * batch_size
        nonempty = [i for i, row in enumerate(gen_rows) if row]
        t_end = t_gen
        if nonempty:
            rows, starts, lengths = [], [], []
            for i in nonempty:
                full = list(batch_prompt_ids[i]) + gen_rows[i]
                rows.append(full)
                starts.append(len(batch_prompt_ids[i]))
                lengths.append(len(gen_rows[i]))
            max_len = max(len(r) for r in rows)
            full_ids = torch.full(
                (len(rows), max_len), int(pad_id), dtype=torch.long, device=device
            )
            full_mask = torch.zeros(
                (len(rows), max_len), dtype=torch.long, device=device
            )
            for j, r in enumerate(rows):
                full_ids[j, : len(r)] = torch.as_tensor(r, dtype=torch.long, device=device)
                full_mask[j, : len(r)] = 1
            with torch.no_grad():
                outputs = model(input_ids=full_ids, attention_mask=full_mask)
                logprobs = gather_token_logprobs(outputs.logits, full_ids)
            t_end = time.perf_counter()
            for j, (start, length) in enumerate(zip(starts, lengths)):
                logprob_rows[nonempty[j]] = [
                    float(x) for x in logprobs[j, start : start + length]
                ]

        if self.profile:
            self.timings.append(
                {
                    "prompt_tokens": float(max(lens)),
                    "new_tokens": float(sum(len(r) for r in gen_rows)),
                    "generate_ms": (t_gen - t0) * 1000.0,
                    "logprob_ms": (t_end - t_gen) * 1000.0,
                    "batch": float(batch_size),
                }
            )

        return [
            TurnSample(
                token_ids=row,
                text=text,
                token_logprobs=lp if lp is not None else [],
            )
            for row, text, lp in zip(gen_rows, texts, logprob_rows)
        ]

class VllmTurnBackend:
    name = "vllm-turn"

    def __init__(
        self,
        vllm_gen: Any,
        tokenizer: Any,
        *,
        profile: bool = False,
    ) -> None:
        if getattr(vllm_gen, "logprobs", "missing") is None:
            raise ValueError(
                "VllmTurnBackend 要求 VLLMGeneration(logprobs=0)："
                "logprobs=None 时 vLLM 不返回采样 logprob，多轮轨迹没有"
                "事后重算的机会。"
            )
        self._gen = vllm_gen
        self._tokenizer = tokenizer
        self.profile = bool(profile)
        self.timings: list[dict[str, float]] = []

    # ------------------------------------------------------------------
    def generate_turn(
        self,
        prompt_ids: Sequence[int],
        *,
        max_new_tokens: int,
        temperature: float,
        top_p: float,
    ) -> TurnSample:
        return self.generate_turn_batch(
            [list(prompt_ids)],
            max_new_tokens=max_new_tokens,
            temperature=temperature,
            top_p=top_p,
        )[0]

    def generate_turn_batch(
        self,
        batch_prompt_ids: Sequence[Sequence[int]],
        *,
        max_new_tokens: int,
        temperature: float,
        top_p: float,
    ) -> list[TurnSample]:
        if not batch_prompt_ids:
            return []
        t0 = time.perf_counter()
        _, completion_ids, logprobs, logprob_token_ids, _ = self._gen.generate(
            [list(p) for p in batch_prompt_ids],
            num_generations=1,
            temperature=float(temperature),
            top_p=float(top_p),
            max_tokens=int(max_new_tokens),
        )
        if logprobs is None:
            raise RuntimeError(
                "vLLM 没有返回 logprobs（extract_logprobs 得到 None）。"
                "确认 VLLMGeneration 是用 logprobs=0 构造的。"
            )

        eos_id = self._tokenizer.eos_token_id
        rows: list[list[int]] = []
        lp_rows: list[list[list[float | None]]] = []
        tid_rows: list[list[list[int]]] = []
        for i, seq in enumerate(completion_ids):
            stop = len(seq)
            if eos_id is not None:
                hits = [j for j, t in enumerate(seq) if int(t) == int(eos_id)]
                if hits:
                    stop = hits[0]
            rows.append([int(t) for t in seq[:stop]])
            lp_rows.append(logprobs[i][:stop])
            if logprob_token_ids is not None:
                tid_rows.append(logprob_token_ids[i][:stop])
            else:
                tid_rows.append([])

        sampled = sampled_token_logprobs(rows, lp_rows, tid_rows)
        if sampled is None:
            raise RuntimeError(
                "vLLM 返回的采样 logprob 与 completion 对不齐（长度/候选缺失）。"
                "多轮轨迹无法事后重算，本批按基础设施失败处理。"
            )

        texts = [
            (
                self._tokenizer.decode(
                    torch.as_tensor(row), skip_special_tokens=True
                )
                if row
                else ""
            )
            for row in rows
        ]
        if self.profile:
            self.timings.append(
                {
                    "prompt_tokens": float(max(len(p) for p in batch_prompt_ids)),
                    "new_tokens": float(sum(len(r) for r in rows)),
                    "generate_ms": (time.perf_counter() - t0) * 1000.0,
                    "logprob_ms": 0.0,  # vLLM 直接返回，重算不再存在
                    "batch": float(len(batch_prompt_ids)),
                }
            )
        return [
            TurnSample(token_ids=row, text=text, token_logprobs=lp)
            for row, text, lp in zip(rows, texts, sampled)
        ]

    # ------------------------------------------------------------------
    def sync_weights(self, actor_module: Any = None) -> None:
        """把训练侧权重推到 vLLM 引擎（trainer 每个训练步后 duck-type 调用）。"""
        if actor_module is not None and self._gen.model is not actor_module:
            # resume 后重新加载的模块是不同对象：更新引用，否则推的是旧权重。
            self._gen.model = actor_module
        self._gen.sync_weights()



def _trim_at_eos(row: torch.Tensor, eos_id: int | None) -> torch.Tensor:
    if eos_id is None or row.numel() == 0:
        return row
    hits = (row == int(eos_id)).nonzero(as_tuple=False)
    return row[: int(hits[0])] if hits.numel() else row