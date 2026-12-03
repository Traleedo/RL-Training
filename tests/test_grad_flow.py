"""梯度流测试 —— 静默零梯度的唯一可观测信号。

问题
----
``requires`` 只声明「字段存在」，没声明「字段可微」。一个 loss term 完全可能
把 detached 的 ``rollout_logprobs`` 当可微输入用：

- ``backward()`` 不报错（那个张量只是不参与图，不是无解）；
- 策略梯度项恒为 0，只剩 KL 项在下降；
- loss 曲线下降得还挺好看。

这类 bug 没有异常、没有 warning，唯一的信号就是「某个应该在学的参数梯度是 0」。
所以本测试对**每一个注册的 loss term** 都实际做一次 ``backward()``，
断言它声明的每个 ``grad_fields`` 都真的拿到了非零且有限的梯度。

这也顺带守住了 ``grad_fields`` 这个声明的诚实性：声明了却没用到，
或者用到了却没声明，都会在这里露馅。
"""

from __future__ import annotations

import pytest
import torch

from core import interfaces as F
from core import registry
from core.base_loss import LossTerm
from core.batch import Batch


def make_grad_batch(batch_size: int = 4, length: int = 6) -> Batch:
    """构造一个所有保留字段齐全、可微字段带 requires_grad 的批次。

    prompt 位置（前 2 列）的 mask 置 0，模拟真实的 response_mask 形状 ——
    这样「把 prompt 位置的 0 也算进均值」这类分母错误也会影响梯度值。

    ``advantages`` 刻意取**每条序列一个常数、在 response 段内广播**的形状，
    这正是 ``advantage/broadcast`` 在这条无 critic 路径上产出的东西。不用逐
    token 随机值，是因为那是框架自己会拒绝的输入（``gspo`` 要求序列级优势，
    而且它的 ``requires`` 里没有任何东西能表达这一点）—— 拿它当通用 fixture，
    测到的就不是梯度流，而是一个真实存在的契约违规。

    代价要说清楚：这个 fixture 因此**只覆盖序列级优势这一种形状**。将来若
    新增一个真正需要逐 token 优势的项（GAE 系的项），它必须自带专门的用例 ——
    一个 fixture 没法同时是两种形状。
    """
    torch.manual_seed(0)
    mask = torch.ones(batch_size, length, dtype=torch.float32)
    mask[:, :2] = 0.0

    return Batch(
        tensors={
            F.INPUT_IDS: torch.randint(0, 8, (batch_size, length)),
            F.ATTENTION_MASK: torch.ones(batch_size, length, dtype=torch.long),
            F.RESPONSE_MASK: mask,
            F.GROUP_IDS: torch.arange(batch_size // 2).repeat_interleave(2),
            # 数据集相位的量。成对数据才提供它，而 GROUP_IDS 上面本来就是
            # 每两行一组，于是这个 fixture 恰好也是一个合法的成对批次 ——
            # DPO 这类 needs_intact_groups 的项才能被自动收录。
            F.PREFERENCE: torch.tensor(
                [1.0, -1.0] * (batch_size // 2), dtype=torch.float32
            ),
            # 行为策略的量：必须是 detached 的
            F.ROLLOUT_LOGPROBS: torch.randn(batch_size, length) - 1.0,
            F.REF_LOGPROBS: torch.randn(batch_size, length) - 1.0,
            F.ROLLOUT_VALUES: torch.randn(batch_size, length),
            F.ADVANTAGES: torch.randn(batch_size, 1) * mask,
            F.RETURNS: torch.randn(batch_size, length),
            # 训练相位的量：必须是可微的
            F.CURR_LOGPROBS: (torch.randn(batch_size, length) - 1.0).requires_grad_(True),
            F.VALUES: torch.randn(batch_size, length).requires_grad_(True),
        },
        non_tensors={F.PROMPT_TEXTS: ["p"] * batch_size,
                     F.RESPONSE_TEXTS: ["r"] * batch_size},
    )


def registered_loss_terms() -> dict[str, type]:
    """取所有注册在 ``loss`` 下、且真的是 LossTerm 子类的实现。

    过滤子类是必要的：别的测试模块里注册的临时桩类也会出现在同一张表里，
    这是注册表全局共享的必然结果，不是 bug。
    """
    table = registry.list_registered("loss")
    names = table if isinstance(table, list) else table.get("loss", [])
    out = {}
    for name in names:
        cls = registry.get("loss", name)
        if isinstance(cls, type) and issubclass(cls, LossTerm) and cls is not LossTerm:
            out[name] = cls
    return out


def test_at_least_one_loss_term_is_covered():
    """守卫测试本身：没有任何 term 被检查的话，下面的循环会空转通过。"""
    assert registered_loss_terms(), "没有发现任何 LossTerm 实现，本测试等于没跑"


@pytest.mark.parametrize("name", sorted(registered_loss_terms()))
def test_loss_term_produces_gradients_on_its_grad_fields(name):
    term = registered_loss_terms()[name]()

    batch = make_grad_batch()
    for field_name in term.grad_fields:
        batch[field_name].grad = None

    loss, metrics = term.compute(batch)

    assert loss.dim() == 0, f"{name} 返回的损失不是 0 维标量"
    assert torch.isfinite(loss), f"{name} 的损失不是有限值"

    loss.backward()

    for field_name in term.grad_fields:
        grad = batch[field_name].grad
        assert grad is not None, (
            f"{name} 声明 grad_fields 包含 {field_name!r}，但 backward() 之后"
            f"它没有梯度 —— 说明它根本没被用进损失里。"
        )
        assert torch.isfinite(grad).all(), f"{name} 对 {field_name} 的梯度里有 NaN/Inf"
        assert grad.abs().sum() > 0, (
            f"{name} 对 {field_name} 的梯度恒为 0。这是最危险的一类静默失效："
            f"训练能跑、loss 会降，但这一项其实什么都没学到。"
        )


@pytest.mark.parametrize("name", sorted(registered_loss_terms()))
def test_grad_fields_are_subset_of_train_phase(name):
    """声明一个永远不会可微的字段是可微的 —— 静态可查，这里再兜一层。"""
    term = registered_loss_terms()[name]()
    assert set(term.grad_fields) <= F.TRAIN_PHASE_FIELDS, (
        f"{name} 的 grad_fields 含训练相位以外的字段："
        f"{sorted(set(term.grad_fields) - F.TRAIN_PHASE_FIELDS)}"
    )


@pytest.mark.parametrize("name", sorted(registered_loss_terms()))
def test_grad_fields_are_actually_declared_as_needed(name):
    """``grad_fields`` 是 ``needed`` 的子集 —— 用了却没声明依赖，等价于偷取
    一个碰巧存在的字段，装配阶段的模型推导会漏掉它。"""
    term = registered_loss_terms()[name]()
    assert set(term.grad_fields) <= set(term.needed), (
        f"{name} 的 grad_fields 里有没在 requires / needed 里声明的字段："
        f"{sorted(set(term.grad_fields) - set(term.needed))}"
    )


def _grad_requiring_leaves(loss: torch.Tensor) -> list[torch.Tensor]:
    """收集 ``loss`` 的计算图里所有 ``requires_grad`` 的叶子张量。"""
    seen: set[int] = set()
    stack = [loss.grad_fn]
    leaves: list[torch.Tensor] = []
    while stack:
        node = stack.pop()
        if node is None or id(node) in seen:
            continue
        seen.add(id(node))
        variable = getattr(node, "variable", None)
        if variable is not None:
            # AccumulateGrad：这就是一个叶子，不再往下走
            leaves.append(variable)
            continue
        stack.extend(nxt for nxt, _ in node.next_functions)
    return leaves


def test_loss_backprops_only_through_train_phase_fields():
    """损失的梯度只能来自训练相位的两个字段。

    这条**替换**掉了早先一个断言「改 detached 字段不改变损失」的版本。
    那个断言对 PPO 的 ratio 项是错的::

        ratio = exp(curr_logprobs - rollout_logprobs)

    这里 ``rollout_logprobs`` 是**合法地**作为分母常量被读的 —— 改它当然会改损失,
    那是 PPO 的定义,不是 bug。所以「损失对它不变」根本不是个成立的不变量。

    真正要守的是「这些量只作为常量参与，梯度不能流到它们身上」，
    于是这里直接检查计算图的叶子：只允许出现训练相位的张量。

    至于「用 detached 字段冒充可微字段」那类真 bug（例如把 ``rollout_logprobs``
    当成当前策略的 logprob 用），由
    ``test_loss_term_produces_gradients_on_its_grad_fields`` 覆盖 ——
    那种写法会让声明的 ``grad_fields`` 拿不到梯度。
    """
    checked = 0
    for name, cls in sorted(registered_loss_terms().items()):
        term = cls()
        batch = make_grad_batch()
        loss, _ = term.compute(batch)
        loss.backward()

        allowed = {id(batch[field]) for field in F.TRAIN_PHASE_FIELDS}
        for leaf in _grad_requiring_leaves(loss):
            assert id(leaf) in allowed, (
                f"{name} 的梯度图里出现了训练相位以外的可微叶子。"
                f"相位 E 之后所有非训练字段都应当已 detach 成常量；"
                f"梯度能流到它们身上，说明有组件把不该可微的东西接进了计算图。"
            )
        checked += 1

    assert checked, "没有检查到任何 loss term，本测试等于没跑"
