"""``VllmRolloutEngine`` 的纯逻辑测试。

完整的 generate 链路需要 vLLM + accelerate + GPU（Linux 训练机），本机只测
不依赖 vLLM 的纯函数：采样 logprob 的抽取规则。
"""

import pytest


def _engine_cls():
    """模块在无 vLLM 的机器上也可导入（VLLMGeneration 有守卫）。"""
    pytest.importorskip("transformers")
    from models.rollout_vllm import VllmRolloutEngine

    return VllmRolloutEngine


# ======================================================================
# _sampled_logprobs：从 top-k 里抽出采样 token 的 logprob
# ======================================================================
def test_sampled_logprobs_single_candidate_is_taken_directly():
    """logprobs=0 请求：每个位置内层维度恰为 1，就是采样 token 自己。"""
    cls = _engine_cls()
    completions = [[5, 7], [9]]
    logprobs = [[[-0.3], [-0.8]], [[-1.2]]]
    token_ids = [[[5], [7]], [[9]]]
    assert cls._sampled_logprobs(completions, logprobs, token_ids) == [
        [-0.3, -0.8],
        [-1.2],
    ]


def test_sampled_logprobs_topk_matched_by_token_id():
    """top-k 请求：采样 token 不一定是 top-1，要按 token id 找。"""
    cls = _engine_cls()
    completions = [[5, 7]]
    # 位置 0：采样 token 5 排第二（top-1 是 3）；位置 1：采样 token 就是 top-1
    logprobs = [
        [[-0.1, -0.5, -0.9], [-0.2, -0.7]],
    ]
    token_ids = [
        [[3, 5, 8], [7, 2]],
    ]
    assert cls._sampled_logprobs(completions, logprobs, token_ids) == [[-0.5, -0.2]]


def test_sampled_logprobs_nan_becomes_none_and_triggers_fallback():
    """NaN 被规范化成 None —— 采样 logprob 缺失，调用方应退回重算。"""
    cls = _engine_cls()
    assert cls._sampled_logprobs([[5]], [[[None]]], [[[5]]]) is None


def test_sampled_logprobs_length_mismatch_triggers_fallback():
    """logprob 序列长度与 completion 对不齐（EOS 截断差异）→ 退回重算。"""
    cls = _engine_cls()
    assert cls._sampled_logprobs([[5, 7]], [[[-0.1]]], [[[5]]]) is None


def test_sampled_logprobs_missing_sampled_token_triggers_fallback():
    """采样 token 不在候选里（契约破坏）→ 退回重算而不是静默给错值。"""
    cls = _engine_cls()
    # completion 是 7，候选里只有 3
    assert cls._sampled_logprobs([[7]], [[[-0.1, -0.5]]], [[[3, 8]]]) is None
