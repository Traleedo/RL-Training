"""swanlab 日志后端。

两条重要的性质，都在这里钉住：

1. **没装 swanlab 时它是安全的 no-op** —— 这是本机的默认路径，也是「日志后端
   不允许让训练挂掉」这条约定的具体形态。
2. **装了就照常转发** —— 用一个假的 ``swanlab`` 模块注入 ``sys.modules`` 来验，
   所以测试本身既不联网也不需要真的装 swanlab。
"""

from __future__ import annotations

import sys
import types

import pytest
from omegaconf import OmegaConf

from components.loggers.swanlab import SwanlabLogger
from core.registry import is_registered


class _FakeRun:
    """冒充 ``swanlab.init()`` 的返回值。"""

    def __init__(self) -> None:
        self.logged: list[tuple[dict[str, float], int]] = []
        self.config = _FakeConfig()
        self.finished = 0

    def log(self, metrics: dict[str, float], step: int | None = None) -> None:
        self.logged.append((dict(metrics), step))


class _FakeConfig:
    def __init__(self) -> None:
        self.updates: list[dict] = []

    def update(self, payload, allow_val_change: bool = False) -> None:
        self.updates.append({"payload": payload, "allow_val_change": allow_val_change})


@pytest.fixture
def fake_swanlab(monkeypatch):
    """把一个假的 swanlab 模块塞进 sys.modules，并返回它。"""
    module = types.ModuleType("swanlab")
    module.runs = []          # type: ignore[attr-defined]
    module.finished = 0       # type: ignore[attr-defined]

    def init(**kwargs):
        run = _FakeRun()
        run.init_kwargs = kwargs    # type: ignore[attr-defined]
        module.runs.append(run)     # type: ignore[attr-defined]
        return run

    def finish() -> None:
        module.finished += 1        # type: ignore[attr-defined]

    module.init = init          # type: ignore[attr-defined]
    module.finish = finish      # type: ignore[attr-defined]
    monkeypatch.setitem(sys.modules, "swanlab", module)
    return module


@pytest.fixture
def no_swanlab(monkeypatch):
    """模拟「没装 swanlab」—— 让 import 失败。"""
    monkeypatch.setitem(sys.modules, "swanlab", None)
    # sys.modules 里放 None 会让 `import swanlab` 抛 ImportError，正确。


def test_registered():
    assert is_registered("logger", "swanlab")


# ---- 装了 swanlab 的路径 -----------------------------------------------
def test_log_forwards_metrics_and_step(fake_swanlab):
    logger = SwanlabLogger(project="p")
    logger.log({"train/loss": 1.5}, step=3)
    run = fake_swanlab.runs[0]
    assert run.logged == [({"train/loss": 1.5}, 3)]


def test_every_n_steps_one_logs_every_step(fake_swanlab):
    logger = SwanlabLogger(every_n_steps=1)
    for step in range(1, 6):
        logger.log({"train/loss": float(step)}, step=step)
    assert [step for _, step in fake_swanlab.runs[0].logged] == [1, 2, 3, 4, 5]


def test_every_n_steps_throttles(fake_swanlab):
    # 与 console 同一套约定：只在 step % every_n_steps == 0 时写。
    logger = SwanlabLogger(every_n_steps=2)
    for step in range(1, 6):
        logger.log({"train/loss": float(step)}, step=step)
    assert [step for _, step in fake_swanlab.runs[0].logged] == [2, 4]


def test_every_n_steps_skips(fake_swanlab):
    logger = SwanlabLogger(every_n_steps=3)
    for step in range(1, 7):
        logger.log({"train/loss": float(step)}, step=step)
    assert [step for _, step in fake_swanlab.runs[0].logged] == [3, 6]


def test_run_name_falls_back_to_trainer_run_name(fake_swanlab):
    logger = SwanlabLogger()
    logger.log_config(OmegaConf.create({"trainer": {"run_name": "grpo-42"}}))
    assert fake_swanlab.runs[0].init_kwargs["experiment_name"] == "grpo-42"


def test_explicit_run_name_wins(fake_swanlab):
    logger = SwanlabLogger(run_name="explicit")
    logger.log_config(OmegaConf.create({"trainer": {"run_name": "from-cfg"}}))
    assert fake_swanlab.runs[0].init_kwargs["experiment_name"] == "explicit"


def test_log_config_records_hparams(fake_swanlab):
    logger = SwanlabLogger()
    cfg = OmegaConf.create({"optim": {"lr": 0.001}, "trainer": {"run_name": "x"}})
    logger.log_config(cfg)
    payload = fake_swanlab.runs[0].config.updates[0]["payload"]
    assert payload["optim"]["lr"] == 0.001


def test_init_kwargs_passthrough(fake_swanlab):
    # workspace/group/tags/mode/logdir 透传给 swanlab.init
    logger = SwanlabLogger(
        workspace="org", group="g", tags=["a", "b"],
        mode="offline", logdir="/tmp/swanlog",
    )
    logger.log({"train/loss": 1.0}, step=1)
    kw = fake_swanlab.runs[0].init_kwargs
    assert kw["workspace"] == "org"
    assert kw["group"] == "g"
    assert kw["tags"] == ["a", "b"]
    assert kw["mode"] == "offline"
    assert kw["logdir"] == "/tmp/swanlog"
    assert "project" in kw and "experiment_name" in kw


def test_init_is_lazy_and_happens_once(fake_swanlab):
    logger = SwanlabLogger()
    assert fake_swanlab.runs == []          # 构造时不 init
    logger.log({"train/loss": 1.0}, step=1)
    logger.log({"train/loss": 2.0}, step=2)
    assert len(fake_swanlab.runs) == 1      # 只 init 一次


def test_close_calls_finish(fake_swanlab):
    logger = SwanlabLogger()
    logger.log({"train/loss": 1.0}, step=1)
    logger.close()
    assert fake_swanlab.finished == 1
    assert logger._run is None


def test_close_without_run_is_noop(fake_swanlab):
    SwanlabLogger().close()
    assert fake_swanlab.finished == 0


# ---- 没装 swanlab 的路径（本机默认）-----------------------------------
def test_missing_swanlab_degrades_to_noop(no_swanlab):
    logger = SwanlabLogger()
    logger.log_config(OmegaConf.create({"trainer": {"run_name": "x"}}))
    logger.log({"train/loss": 1.0}, step=1)
    logger.close()                        # 三个都不该抛
    assert logger._run is None


def test_init_failure_degrades_to_noop(monkeypatch):
    module = types.ModuleType("swanlab")

    def boom(**kwargs):
        raise RuntimeError("network unreachable")

    module.init = boom                    # type: ignore[attr-defined]
    module.finish = lambda: None          # type: ignore[attr-defined]
    monkeypatch.setitem(sys.modules, "swanlab", module)

    logger = SwanlabLogger()
    logger.log_config(OmegaConf.create({"trainer": {"run_name": "x"}}))
    logger.log({"train/loss": 1.0}, step=1)
    logger.close()                        # init 失败也必须安静降级
    assert logger._run is None


def test_log_survives_step_unsupported(fake_swanlab):
    # 极旧版 swanlab 的 log() 不收 step —— 退回自动步进而不是炸掉
    module = fake_swanlab

    class _OldRun:
        def __init__(self) -> None:
            self.calls: list[dict] = []
            self.config = _FakeConfig()

        def log(self, metrics) -> None:
            self.calls.append(dict(metrics))

    def init(**kwargs):
        run = _OldRun()
        module.runs.append(run)
        return run

    module.init = init                    # type: ignore[attr-defined]
    logger = SwanlabLogger()
    logger.log({"train/loss": 1.0}, step=1)
    assert module.runs[-1].calls == [{"train/loss": 1.0}]
