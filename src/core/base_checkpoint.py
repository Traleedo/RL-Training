
from __future__ import annotations

import random
from abc import abstractmethod
from dataclasses import dataclass, field
from typing import Any

import numpy as np
import torch

from core.component import Component

__all__ = ["TrainerState", "Checkpointer"]


@dataclass
class TrainerState:
    """一次断点续训需要的全部状态。"""

    step: int = 0

    #: 权重。LoRA 场景下只含 adapter + 基座指纹
    actor: dict[str, Any] | None = None
    critic: dict[str, Any] | None = None

    #: 优化器与调度器。注意 critic 可能根本没有优化器
    optimizer: dict[str, Any] | None = None
    critic_optimizer: dict[str, Any] | None = None
    lr_scheduler: dict[str, Any] | None = None

    #: 四路随机数状态，缺一不可复现
    rng: dict[str, Any] = field(default_factory=dict)

    #: 数据加载游标
    sampler_pos: int | None = None

    #: 配置指纹
    cfg_hash: str = ""

    extra: dict[str, Any] = field(default_factory=dict)

    # ------------------------------------------------------------------
    @staticmethod
    def capture_rng() -> dict[str, Any]:
        """抓取四路随机数状态。"""
        state: dict[str, Any] = {
            "python": random.getstate(),
            "numpy": np.random.get_state(),
            "torch": torch.get_rng_state(),
        }
        if torch.cuda.is_available():
            state["cuda"] = torch.cuda.get_rng_state_all()
        return state

    @staticmethod
    def restore_rng(state: dict[str, Any]) -> None:
        """恢复四路随机数状态。缺失的路径会被跳过。"""
        if "python" in state:
            random.setstate(state["python"])
        if "numpy" in state:
            np.random.set_state(state["numpy"])
        if "torch" in state:
            torch.set_rng_state(state["torch"])
        if "cuda" in state and torch.cuda.is_available():
            torch.cuda.set_rng_state_all(state["cuda"])


class Checkpointer(Component):
    category = "checkpointer"

    requires = frozenset()

    def __init__(self, save_dir: str = "checkpoints", every_n_steps: int = 0) -> None:
        super().__init__()
        self.save_dir = str(save_dir)
        #: 每多少步自动存一次；0 表示只手动存
        self.every_n_steps = int(every_n_steps)

    @abstractmethod
    def save(self, state: TrainerState, path: str) -> None:
        """把状态写到 ``path``。"""
        raise NotImplementedError

    @abstractmethod
    def load(self, path: str) -> TrainerState:
        """从 ``path`` 读回状态。"""
        raise NotImplementedError

    @abstractmethod
    def latest(self, save_dir: str) -> str | None:
        """返回 ``save_dir`` 下最新的 checkpointer 路径，没有则返回 ``None``。

        用于 ``resume: latest`` 这种配置。
        """
        raise NotImplementedError

    def path_for_step(self, save_dir: str | None, step: int) -> str:
        """第 ``step`` 步的存档路径。子类可以覆盖以改变命名规则。"""
        base = (save_dir or self.save_dir).rstrip("/")
        return f"{base}/step_{step:08d}"
