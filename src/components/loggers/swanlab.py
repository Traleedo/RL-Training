"""SwanLab 日志后端。

``swanlab`` 是**可选依赖**：没装、或者初始化失败（未登录 / 连不上外网）时，
这个后端降级成 no-op 并打一条 WARNING，训练照跑 —— 日志后端不该有能力
让整个训练挂掉。所以 ``import swanlab`` 一律写在方法体里，模块顶层不 import。

用法（``configs/base.yaml`` 里有注释好的示例）::

    loggers:
      - type: console
        every_n_steps: 1
      - type: swanlab
        project: rl-training
        mode: offline        # 没外网时；也可 export SWANLAB_MODE=offline

没装时::

    pip install swanlab      # 首次使用先 swanlab login 配置 API key
"""

from __future__ import annotations

import logging
from typing import Any

from core.base_logger import Logger
from core.registry import register

__all__ = ["SwanlabLogger"]

logger = logging.getLogger(__name__)


@register("logger", "swanlab")
class SwanlabLogger(Logger):
    """把指标转发给 swanlab（swanlab.cn）。"""

    def __init__(
        self,
        project: str = "rl-training",
        workspace: str | None = None,
        run_name: str | None = None,
        group: str | None = None,
        tags: list[str] | None = None,
        mode: str | None = None,
        logdir: str | None = None,
        every_n_steps: int = 1,
    ) -> None:
        super().__init__()
        self.project = project
        #: 组织空间名（对齐 wandb 的 entity 语义）。None = 个人空间。
        self.workspace = workspace
        self.run_name = run_name
        self.group = group
        self.tags = list(tags) if tags else None
        #: online / offline / disabled / local。None 时交给 swanlab 自己决定
        #: （它会读 SWANLAB_MODE 环境变量；online 失败默认回落 offline）。
        self.mode = mode
        #: 离线看板日志目录；None 用 swanlab 默认（./swanlog）。
        self.logdir = logdir
        self.every_n_steps = int(every_n_steps)
        #: ``swanlab.init()`` 的返回值；None 表示没起来（没装 / 失败 / 还没 init）。
        self._run: Any = None
        self._tried = False

    # ------------------------------------------------------------------
    # 生命周期
    # ------------------------------------------------------------------
    def _ensure_run(self, run_name: str | None = None) -> None:
        """惰性初始化。没装或是初始化失败时把自己变成 no-op，不抛异常。"""
        if self._run is not None or self._tried:
            return
        self._tried = True
        try:
            import swanlab
        except ImportError:
            logger.warning(
                "配置里开了 swanlab 日志后端，但没有安装 swanlab —— 已降级为 "
                "no-op，训练不受影响。要启用：pip install swanlab"
            )
            return
        try:
            kwargs: dict[str, Any] = {
                "project": self.project,
                "experiment_name": self.run_name or run_name,
            }
            if self.workspace is not None:
                kwargs["workspace"] = self.workspace
            if self.group is not None:
                kwargs["group"] = self.group
            if self.tags:
                kwargs["tags"] = self.tags
            if self.mode is not None:
                kwargs["mode"] = self.mode
            if self.logdir is not None:
                kwargs["logdir"] = self.logdir
            self._run = swanlab.init(**kwargs)
        except Exception as exc:  # noqa: BLE001 - 任何 init 失败都该降级而非中断训练
            logger.warning("swanlab.init 失败，已降级为 no-op：%r", exc)
            self._run = None

    def log_config(self, cfg: Any) -> None:
        """把配置写进 swanlab 的 config。同时是延迟初始化的触发点。

        ``trainer`` 建完 logger 就调这个，所以 ``run_name`` 能从这里兜底 ——
        用户不必在 YAML 里和 ``trainer.run_name`` 写两遍。
        """
        run_name = None
        try:
            run_name = str(cfg.trainer.get("run_name", "")) or None
        except Exception:  # noqa: BLE001 - cfg 不是 DictConfig 时忽略
            pass
        self._ensure_run(run_name=run_name)
        if self._run is None:
            return

        try:
            from omegaconf import OmegaConf

            payload = (
                OmegaConf.to_container(cfg, resolve=True)
                if OmegaConf.is_config(cfg)
                else cfg
            )
        except Exception:  # noqa: BLE001
            payload = str(cfg)
        try:
            # swanlab 的 run.config 是可变映射
            self._run.config.update(payload)
        except Exception as exc:  # noqa: BLE001
            logger.warning("swanlab 记录配置失败（不影响训练）：%r", exc)

    def log(self, metrics: dict[str, float], step: int, prefix: str = "train") -> None:
        self._ensure_run()
        if self._run is None:
            return
        if self.every_n_steps > 1 and step % self.every_n_steps != 0:
            return
        try:
            self._run.log(metrics, step=step)
        except TypeError:
            # 极旧版 swanlab 的 log 不收 step —— 退回自动步进
            self._run.log(metrics)

    def close(self) -> None:
        if self._run is None:
            return
        try:
            import swanlab

            swanlab.finish()
        except Exception as exc:  # noqa: BLE001
            logger.warning("swanlab.finish 失败：%r", exc)
        finally:
            self._run = None
