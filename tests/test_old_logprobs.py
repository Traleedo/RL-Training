"""老 logprob 不被刷新 —— 整份设计里最值钱的测试。

为什么这个 bug 特别危险
-----------------------
PPO 的 ratio 是 ``exp(logπ_θ - logπ_old)``，其中 ``logπ_old`` 必须是
**rollout 那一刻**的值，在整个 epoch × minibatch 循环里恒定不变。

如果第 2 个 epoch 用第 1 个 epoch 更新后的参数重算 ``logπ_old``，
会发生什么？

- 不报错。形状对得上，数值也「看着正常」。
- ratio 恒等于 1（因为 old 和 current 是同一个前向算的）。
- 裁剪彻底失效，策略梯度退化，KL 项的权重被静默放大。

这是「训练能跑、曲线正常、结果不对」这一类最难查的问题。
所以这里要真的跑两个 epoch，把 loss term 实际看到的张量抓下来逐元素比对。

三道防线
--------
1. 字段名物理分离：``rollout_logprobs`` 与 ``curr_logprobs``，``actor.logprobs``
   只写后者；
2. 阶段 E 的 ``freeze()``：之后写 ``rollout_logprobs`` 直接抛 KeyError；
3. 本测试。

三者的关系是「越多越好」而不是「有一个就够」：freeze 只保护 Batch 对象本身，
拦不住「重算一遍写进另一个字段」这种绕法；测试则是端到端的兜底。
"""

from __future__ import annotations

import pytest
import torch
from omegaconf import OmegaConf

from core import interfaces as F
from core.base_loss import LossTerm
from core.registry import register
from core.tensor_ops import masked_mean
from engine.rl_trainer import RLTrainer

from tests.fixtures import make_config

PROMPTS = ["甲", "乙", "丙", "丁"]

#: 每次 compute 调用现场记录下来的东西
RECORDS: list[dict] = []


@register("loss", "fixture_recording_policy")
class RecordingPolicyLoss(LossTerm):
    """策略梯度项，外加一个副作用：把这次调用实际看到的张量记下来。

    测试需要知道「loss term 眼里的 old logprob 是什么」，而不是「trainer 以为
    自己传了什么」。这个区别正是能抓住上述 bug 的关键。
    """

    requires = frozenset(
        {F.CURR_LOGPROBS, F.RESPONSE_MASK, F.ADVANTAGES, F.ROLLOUT_LOGPROBS}
    )
    grad_fields = frozenset({F.CURR_LOGPROBS})

    def name(self) -> str:
        return "fixture_recording_policy"

    def compute(self, batch):
        record = {
            "rollout": batch[F.ROLLOUT_LOGPROBS].detach().clone(),
            "curr": batch[F.CURR_LOGPROBS].detach().clone(),
            "frozen": set(batch.frozen),
        }
        if not RECORDS:
            # 第一次调用时顺便验证写保护真的armed了。在别的测试里单独验
            # freeze() 是够的，但那只证明 API 正确，不证明 trainer 真的调了它。
            try:
                batch[F.ROLLOUT_LOGPROBS] = torch.zeros_like(batch[F.ROLLOUT_LOGPROBS])
                record["write_blocked"] = False
            except KeyError:
                record["write_blocked"] = True
        RECORDS.append(record)

        mask = batch[F.RESPONSE_MASK]
        loss = -masked_mean(batch[F.CURR_LOGPROBS] * batch[F.ADVANTAGES], mask)
        return loss, {"seen": float(mask.sum())}


@pytest.fixture(scope="module")
def records():
    """跑一个完整的 train_step（epochs=2），返回现场记录。"""
    RECORDS.clear()
    cfg = make_config("grpo_like")
    cfg.algorithm.epochs = 2
    cfg.algorithm.mini_batch_size = 4
    cfg.algorithm.losses = OmegaConf.create(
        [{"type": "fixture_recording_policy", "weight": 1.0}]
    )

    trainer = RLTrainer(cfg)
    trainer.train_step(PROMPTS)
    return RECORDS


def test_recording_loss_was_actually_exercised(records):
    """先确认测试本身有效 —— 否则下面若干断言会在空列表上「通过」。"""
    assert len(records) == 2 * (16 // 4), "2 个 epoch × 4 个 mini-batch"
    assert all(r["rollout"].shape == r["curr"].shape for r in records)


def test_write_protection_is_actually_armed(records):
    """trainer 真的调了 freeze()，而不只是 core 里有个没人用的 API。"""
    assert records[0]["write_blocked"] is True
    assert all(F.ROLLOUT_LOGPROBS in r["frozen"] for r in records)


def test_rollout_logprobs_are_identical_across_epochs(records):
    """核心断言：整个训练循环里 old logprob 一个比特都没变过。"""
    half = len(records) // 2
    first = torch.cat([r["rollout"] for r in records[:half]])
    second = torch.cat([r["rollout"] for r in records[half:]])

    # 每个 epoch 都覆盖全部 16 行，只是 mini-batch 顺序不同（shuffle）。
    assert first.shape == second.shape == (16, first.shape[1])

    # 排序后比较，消除 shuffle 带来的顺序差异。
    #
    # 用 torch.equal 而不是 allclose：这些张量应当是**同一份数据的拷贝**，
    # 任何微小的数值差异都说明有人重算过它。
    assert torch.equal(
        torch.sort(first.flatten()).values, torch.sort(second.flatten()).values
    ), "rollout_logprobs 在第 2 个 epoch 被刷新了（old logprob 必须是冻结的）"


def test_curr_logprobs_do_change_across_epochs(records):
    """反向断言：当前策略的 logprob 必须随参数更新而变化。

    如果这一条不过，说明参数根本没更新 —— 那么上一条测试就是假阳性
    （不是「old 被保护得好」，而是「根本没训练」）。
    """
    half = len(records) // 2
    first = torch.cat([r["curr"] for r in records[:half]]).flatten()
    second = torch.cat([r["curr"] for r in records[half:]]).flatten()

    assert not torch.allclose(
        torch.sort(first).values, torch.sort(second).values, atol=1e-7
    ), "参数更新之后 curr_logprobs 居然没变，训练循环可能根本没在更新参数"


def test_old_and_current_are_different_tensors_in_the_same_call(records):
    """同一个 compute 调用里，old 与 current 必须是两个不同的东西。

    这正是「ratio 恒为 1 = 裁剪失效」的检测点：step 0 的第一个 minibatch
    两者应该相等（策略还没变），但在后续 minibatch 里必须已经分叉。
    """
    drifts = [float((r["curr"] - r["rollout"]).abs().max()) for r in records]
    assert drifts[0] == pytest.approx(0.0, abs=1e-6), (
        "第一个 minibatch 训练前，curr 与 rollout 应当完全一致 —— "
        "不一致说明 rollout 时算的 logprob 与训练前向不是同一个东西"
    )
    assert max(drifts) > 0.0, "整个训练过程里 curr 从未偏离 rollout，梯度可能没生效"
