"""``src/generation`` 的测试。

``VLLMGeneration``/``VLLMClient`` 需要 vLLM 与 accelerate（Linux 训练机才有），
本机（Windows）没有 —— 用 ``pytest.importorskip`` 守卫，装了才跑，没有就跳过。
``DistributedBackend`` 只依赖 torch + accelerate 的 state 协议，可以用假对象测。
"""

import pytest


# ======================================================================
# DistributedBackend —— 纯 torch 即可测（假 accelerator）
# ======================================================================
class _FakeState:
    """模拟 accelerate.state 里 DistributedBackend 读取的两个属性。"""

    def __init__(self, deepspeed_plugin=None, fsdp_plugin=None):
        self.deepspeed_plugin = deepspeed_plugin
        self.fsdp_plugin = fsdp_plugin


class _FakeAccelerator:
    def __init__(self, deepspeed_plugin=None, fsdp_plugin=None):
        self.state = _FakeState(deepspeed_plugin, fsdp_plugin)


class _FakePlugin:
    def __init__(self, zero_stage=None, fsdp_version=None):
        if zero_stage is not None:
            self.zero_stage = zero_stage
        if fsdp_version is not None:
            self.fsdp_version = fsdp_version


def test_distributed_backend_is_noop_for_plain_single_process():
    from generation.distributed import DistributedBackend

    dist = DistributedBackend(_FakeAccelerator())
    assert not dist.is_fsdp
    assert not dist.is_zero3
    # 两个上下文管理器都应该是 no-op：进去出来，参数与状态不变
    with dist.gather_params([]):
        pass
    with dist.summon_full_params(object()):
        pass


def test_distributed_backend_detects_zero3():
    from generation.distributed import DistributedBackend

    dist = DistributedBackend(_FakeAccelerator(deepspeed_plugin=_FakePlugin(zero_stage=3)))
    assert dist.is_zero3
    assert not dist.is_fsdp


def test_distributed_backend_detects_fsdp_version():
    from generation.distributed import DistributedBackend

    dist = DistributedBackend(_FakeAccelerator(fsdp_plugin=_FakePlugin(fsdp_version=2)))
    assert dist.is_fsdp
    assert dist.fsdp_version == 2
    assert not dist.is_zero3
    # FSDP2 的 summon_full_params 必须是 no-op（FSDP2 参数常驻可访问）
    with dist.summon_full_params(object()):
        pass


# ======================================================================
# 需要 accelerate（不装 vLLM 也能跑的部分）
# ======================================================================
def test_vllm_generation_module_helpers():
    pytest.importorskip("accelerate")
    from generation.vllm_generation import ensure_master_addr_port

    # 不设置时给默认值；已设置时绝不覆盖（并发 run 不串台）
    import os

    saved = {k: os.environ.get(k) for k in ("MASTER_ADDR", "MASTER_PORT")}
    try:
        os.environ.pop("MASTER_ADDR", None)
        os.environ.pop("MASTER_PORT", None)
        ensure_master_addr_port()
        assert os.environ["MASTER_ADDR"] == "localhost"
        assert int(os.environ["MASTER_PORT"]) > 0

        os.environ["MASTER_PORT"] = "29501"
        ensure_master_addr_port()
        assert os.environ["MASTER_PORT"] == "29501"
    finally:
        for key, value in saved.items():
            if value is None:
                os.environ.pop(key, None)
            else:
                os.environ[key] = value


def test_extract_logprobs_shapes_and_rank_order():
    pytest.importorskip("accelerate")
    from generation.vllm_generation import extract_logprobs

    class _LP:  # 模拟 vLLM 的 Logprob
        def __init__(self, rank, logprob):
            self.rank = rank
            self.logprob = logprob

    class _Completion:
        def __init__(self, logprobs):
            self.logprobs = logprobs

    class _RequestOutput:
        def __init__(self, completions):
            self.outputs = completions

    # 位置 0：rank 2 的 token 概率最高但乱序给出；位置 1：NaN → None
    seq = [
        {7: _LP(rank=2, logprob=-1.0), 3: _LP(rank=1, logprob=-0.5), 5: _LP(rank=0, logprob=-0.1)},
        {9: _LP(rank=0, logprob=float("nan"))},
    ]
    outputs = [_RequestOutput([_Completion(seq)])]
    logprobs, token_ids = extract_logprobs(outputs)
    assert token_ids == [[5, 3, 7], [9]]
    assert logprobs == [[-0.1, -0.5, -1.0], [None]]
    # logprobs=None 的 completion → (None, None)，调用方据此走"无 logprobs"路径
    assert extract_logprobs([_RequestOutput([_Completion(None)])]) == (None, None)


# ======================================================================
# 需要 vLLM 的完整链路（只在本项目使用的 Linux 训练机上跑）
# ======================================================================
def test_vllm_client_generate_contract():
    pytest.importorskip("vllm")
    pytest.importorskip("requests")
    from generation.vllm_client import parse_generate_logprobs, parse_logprobs

    # 两个解析器都要认得"采样 token 不在 top-N 里"的情况：采样条目必须被并进去
    choices = [
        {
            "content": [
                {"token_id": 42, "logprob": -0.2, "top_logprobs": [{"token_id": 7, "logprob": -0.1}]},
            ]
        }
    ]
    logprobs, token_ids = parse_generate_logprobs(choices)
    assert token_ids == [[7, 42]]
    assert logprobs == [[-0.1, -0.2]]
