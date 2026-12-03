"""骨架抽取的两条底线：**真的共用了**，以及**没有漏进领域知识**。

为什么要用测试守住
------------------
第 1 步（抽出 ``Trainer`` 基类）是一次**纯重构**，它的价值全部押在两件事上：

1. 那批容易出错的基础设施（seed / optimizer / checkpoint / resume / 配置指纹 /
   epoch 循环）确实**只有一份**。如果哪天有人为了「就改一下 RLTrainer 的 resume」
   而在子类里重新定义一遍，两份实现会立刻开始漂移 —— 而漂移的表现是
   「离线模型的 resume 对不上」，不是异常。
2. 基类确实**不认识强化信号**。一旦 ``Trainer`` 里出现 ``reward`` / ``advantage``
   这种标识符，就说明领域知识漏进了骨架 —— 下一个算法家族（比如只做 SFT 的
   最小用法）继承它时会被迫理解一些它根本用不到的概念。

第 2 条尤其容易违反，因为它的形式总是很无辜：「基类顺手把 advantages 也存进
state_dict 不就好了吗」。所以扫描时**忽略字符串与文档字符串** —— 文档里为了
解释「基类里不该出现 reward」而写下 ``reward`` 这个词是正当的，代码里出现不是。
"""

from __future__ import annotations

import ast
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "src"
BASE = SRC / "engine" / "trainer.py"
RL = SRC / "engine" / "rl_trainer.py"

#: 基类里不许出现的标识符。它们全都是「强化信号长什么样」的词汇。
FORBIDDEN_IN_BASE = (
    "reward",
    "advantage",
    "rollout",
    "scorer",
    "preference",
    "reference",
    "critic",
    "teacher",
)

#: 骨架负责的基础设施。这些方法只该在基类里定义一次。
SKELETON_METHODS = (
    "_set_seed",
    "_build_optimizer",
    "_build_scheduler",
    "_cfg_hash",
    "_validate",
    "state_dict",
    "save_checkpoint",
    "resume",
    "close",
    "_finish_step",
    "_aggregate",
)


def identifiers(path: Path) -> set[str]:
    """收集文件里所有**标识符**：名字、属性名、参数名、关键字名。

    刻意不含 ``ast.Constant`` —— 字符串与文档字符串里的领域词汇是解释，不是漏。
    """
    tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    found: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Name):
            found.add(node.id)
        elif isinstance(node, ast.Attribute):
            found.add(node.attr)
            # 属性的根：self.actor.parameters 里的 actor 必须被看见
            base = node
            while isinstance(base, ast.Attribute):
                base = base.value
            if isinstance(base, ast.Name):
                found.add(base.id)
        elif isinstance(node, ast.arg):
            found.add(node.arg)
        elif isinstance(node, ast.keyword) and node.arg:
            found.add(node.arg)
        elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            found.add(node.name)
    return found


def defined_methods(path: Path) -> set[str]:
    """文件里**定义**的方法名（不含继承来的）。"""
    tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    out: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.ClassDef):
            for item in node.body:
                if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    out.add(item.name)
    return out


def test_both_files_exist():
    assert BASE.is_file(), f"骨架文件不存在：{BASE}"
    assert RL.is_file(), f"RL 子类文件不存在：{RL}"


def test_base_class_declares_the_skeleton():
    """骨架方法必须在基类里定义 —— 否则下面那条「子类不再定义」就没有意义。"""
    defined = defined_methods(BASE)
    missing = [m for m in SKELETON_METHODS if m not in defined]
    assert not missing, (
        f"Trainer 基类里缺少这些骨架方法：{missing}。"
        f"它们属于「不知道信号是什么」的那部分，两个家族都要用。"
    )


@pytest.mark.parametrize("method", SKELETON_METHODS)
def test_rl_trainer_does_not_redefine_skeleton(method: str):
    """RLTrainer 里**不再定义**骨架方法 —— 这是「共用」而不是「复制两份」。"""
    assert method not in defined_methods(RL), (
        f"RLTrainer 重新定义了 {method}()。骨架必须只有一份："
        f"两份实现会开始漂移，而漂移只表现为「resume 对不上」，不会有异常。"
    )


@pytest.mark.parametrize("word", FORBIDDEN_IN_BASE)
def test_base_class_has_no_domain_identifiers(word: str):
    """基类的**代码**里不出现强化信号的词汇（字符串与文档字符串除外）。"""
    found = identifiers(BASE)
    assert word not in found, (
        f"Trainer 基类里出现了标识符 {word!r}。"
        f"骨架一旦认识领域概念，下一个算法家族就得改它，抽象也就白做了。"
        f"把它下移到 RLTrainer，或在基类里换一个中性名字（例如 needed/extra）。"
    )


def test_base_class_does_not_import_domain_modules():
    """基类不许 import 子类或任何组件实现 —— 反向依赖是循环。"""
    tree = ast.parse(BASE.read_text(encoding="utf-8"), filename=str(BASE))
    imported: list[str] = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            imported.extend(a.name for a in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module:
            imported.append(node.module)
    # 只禁**子类**。``components`` 不在禁列 —— 基类里那句 ``import components``
    # 是 ensure_components_registered() 里的惰性扇出，方向是 engine -> components，
    # 本来就是这个方向。
    bad = [
        m for m in imported
        if m.startswith(("engine.rl_trainer", "engine.offline_trainer", "engine.rl_"))
    ]
    assert not bad, f"Trainer 基类反向 import 了：{bad}"


def test_rl_trainer_is_a_subclass():
    """形状检查：RLTrainer 确实继承 Trainer（而不是签名长得像）。"""
    import tests.fixtures  # noqa: F401  # 触发 fixture 组件注册

    from engine.rl_trainer import RLTrainer
    from engine.trainer import Trainer

    assert issubclass(RLTrainer, Trainer)
    assert RLTrainer is not Trainer


def test_rl_trainer_owns_the_training_loop():
    """反向的形状检查：RL 特有的东西**必须**在子类里，没有被误搬进基类。

    与上面那条互补。上面防「骨架被复制」，这条防「领域知识被误抽走」——
    比如把 train_step 提到基类，基类就立刻要认识 rollout 了。
    """
    defined = defined_methods(RL)
    for method in ("train_step", "_build_components", "_assemble", "_validate_domain"):
        assert method in defined, (
            f"RLTrainer 里没有 {method}()。它属于 RL 特有的那部分，"
            f"不该被提到骨架里 —— 基类一旦实现它，就得认识 rollout/scorer。"
        )
