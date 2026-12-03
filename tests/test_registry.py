"""注册表测试。

注册表是「换算法 = 改 YAML」这条链路的入口：YAML 里的字符串要在启动时
被解析成正确的类。所以这里重点验证**报错质量**而不只是功能 ——
「未注册」这个错误在使用者忘记扇出 import 时是最常见的，报错里必须
带上已注册候选和排查提示。
"""

from __future__ import annotations

import ast
from pathlib import Path

import pytest
from omegaconf import OmegaConf

from core import registry
from core.registry import build, get, is_registered, list_registered, register


# ---- 测试用的临时组件 ------------------------------------------------
@register("loss", "unit_dummy_loss")
class DummyLoss:
    def __init__(self, coef: float = 1.0, tag: str = "x") -> None:
        self.coef = float(coef)
        self.tag = tag


@register("processor", "unit_dummy_processor")
class DummyProcessor:
    def __init__(self) -> None:
        self.built = True


@register("loss", "unit_nested_probe")
class NestedProbe:
    def __init__(self, nested=None) -> None:
        self.nested = nested


# =====================================================================
# 注册
# =====================================================================
def test_register_makes_component_visible():
    assert is_registered("loss", "unit_dummy_loss")
    assert "unit_dummy_loss" in list_registered("loss")
    assert get("loss", "unit_dummy_loss") is DummyLoss


def test_same_name_in_different_categories_do_not_collide():
    """键是 (category, name) 二元组 —— 这是双参装饰器的直接收益。"""
    register("scorer", "unit_dummy_loss")(DummyProcessor)
    assert get("loss", "unit_dummy_loss") is DummyLoss
    assert get("scorer", "unit_dummy_loss") is DummyProcessor


def test_duplicate_registration_raises():
    """静默覆盖会让「为什么我改的代码没生效」变成很难查的问题。"""
    with pytest.raises(KeyError, match="已被"):

        @register("loss", "unit_dummy_loss")
        class Another:
            pass


def test_duplicate_registration_with_override():
    class Replacement:
        pass

    register("loss", "unit_override_me")(DummyLoss)
    register("loss", "unit_override_me", override=True)(Replacement)
    assert get("loss", "unit_override_me") is Replacement


def test_unknown_category_rejected():
    """category 写错是最常见的低级错误，在装饰时（而非运行时）就拦住。"""
    with pytest.raises(ValueError, match="未知的 category"):
        register("losss", "whatever")


# =====================================================================
# 构建
# =====================================================================
def test_build_from_string():
    obj = build("loss", "unit_dummy_loss")
    assert isinstance(obj, DummyLoss)
    assert obj.coef == 1.0


def test_build_from_dict_and_dictconfig():
    from_dict = build("loss", {"type": "unit_dummy_loss", "coef": 0.5})
    from_cfg = build("loss", OmegaConf.create({"type": "unit_dummy_loss", "coef": 0.5}))
    assert from_dict.coef == from_cfg.coef == 0.5


def test_build_passes_through_prebuilt_instance():
    """已经是实例就原样返回。这让单测可以直接塞 mock，也让纯 Python 手工组装成为可能。"""
    instance = DummyLoss(coef=3.0)
    assert build("loss", instance) is instance


def test_build_strips_weight_key():
    """weight 归 LossComposition 管，不该被塞进构造函数。

    如果这里不剥掉，每个 loss term 的 __init__ 都得写一个吃灰的 weight 参数。
    """
    obj = build("loss", {"type": "unit_dummy_loss", "weight": 2.0, "coef": 1.0})
    assert isinstance(obj, DummyLoss)
    assert not hasattr(obj, "weight")


def test_build_applies_overrides():
    obj = build("loss", {"type": "unit_dummy_loss"}, coef=7.0)
    assert obj.coef == 7.0


def test_build_does_not_recurse_into_nested_nodes():
    """嵌套 DictConfig 原样传给 __init__，由组件自己决定要不要往下 build。

    隐式递归的坏处：某个普通参数恰好带一个 type 键就会被意外实例化。
    这里 ``nested.type`` 是一个**没注册**的名字 —— 如果 build 递归了，
    就会抛「未注册 whatever」而不是把节点原样传下去。
    """
    node = OmegaConf.create({"type": "unit_nested_probe", "nested": {"type": "whatever"}})
    obj = build("loss", node)
    assert OmegaConf.is_config(obj.nested)
    assert obj.nested["type"] == "whatever"


def test_missing_type_reports_keys():
    with pytest.raises(KeyError, match="缺少 'type' 字段"):
        build("loss", {"coef": 1.0})


def test_unregistered_name_lists_candidates_and_hint():
    with pytest.raises(KeyError) as excinfo:
        build("loss", {"type": "definitely_not_registered"})

    message = str(excinfo.value)
    assert "unit_dummy_loss" in message, "报错要列出已注册的候选"
    assert "components/__init__.py" in message, "报错要提示忘了扇出 import 这个高频原因"


def test_list_registered_all_categories_returns_mapping():
    table = registry.list_registered()
    assert isinstance(table, dict)
    assert "loss" in table


# =====================================================================
# 扇出生效（真实组件）
# =====================================================================
def test_real_components_are_registered():
    """import components 之后，基础设施型组件必须在注册表里。

    这条同时验证了「扇出 import」这个机制本身 —— 如果 components/__init__.py
    少 import 了一个子包，这里会红。
    """
    import components  # noqa: F401

    for category, name in [
        ("logger", "console"),
        ("checkpointer", "local"),
    ]:
        assert is_registered(category, name), f"{category}/{name} 没有被扇出 import"


# =====================================================================
# 上面那条只点名了两个组件。下面这条把它推广到「所有声明过的组件」——
# 因为漏掉一个组件是**静默**的：依赖注册表枚举的测试会少参数化一个用例，
# 于是全部通过，而那个组件从未被检查过。
# =====================================================================
COMPONENTS_DIR = Path(__file__).resolve().parent.parent / "src" / "components"


def _declared_registrations() -> list[tuple[str, str, str]]:
    """静态扫出 ``src/components/`` 里所有 ``@register(category, name)`` 声明。

    刻意**不 import** 这些模块 —— 那正是本测试要检查的事情。
    """
    found: list[tuple[str, str, str]] = []
    for path in sorted(COMPONENTS_DIR.rglob("*.py")):
        tree = ast.parse(path.read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if not isinstance(node, ast.ClassDef):
                continue
            for decorator in node.decorator_list:
                if not isinstance(decorator, ast.Call) or len(decorator.args) < 2:
                    continue
                func = decorator.func
                if (getattr(func, "id", None) or getattr(func, "attr", None)) != "register":
                    continue
                category = ast.literal_eval(decorator.args[0])
                comp_name = ast.literal_eval(decorator.args[1])
                found.append((category, comp_name, f"{path.name}:{node.lineno}"))
    return found


def test_every_declared_component_is_actually_registered():
    """每个写了 ``@register`` 的类都必须真的在注册表里。

    守的是「新增组件 SOP」的第 2 步：在 ``components/<子包>/__init__.py`` 里
    import 它。**import 就是注册** —— 少这一行不会报错，只会让这个组件隐形。
    """
    declared = _declared_registrations()
    assert declared, "没扫到任何 @register 声明，本测试等于没跑"

    missing = [
        f"{category}/{name}（声明于 {where}）"
        for category, name, where in declared
        if not is_registered(category, name)
    ]
    assert missing == [], (
        f"以下组件声明了 @register 但没有被注册：\n"
        + "\n".join(f"  - {item}" for item in missing)
        + "\n最常见的原因是 SOP 第 2 步没做：在对应的 "
        "src/components/<子包>/__init__.py 里 import 它。\n"
        "少这一行，YAML 里引用它会报「未注册的组件」，而依赖注册表枚举的测试"
        "（如 test_grad_flow.py）会**静默漏掉**它 —— 全部通过，但它从未被检查。"
    )

    # 反向确认：真实算法组件确实在表里，而不是这条测试扫到了空集合。
    for category, name in [("advantage", "gae"), ("loss", "ppo_clip")]:
        assert is_registered(category, name), (
            f"{category}/{name} 应当被注册；如果它被改名或删除，"
            f"这条反向确认要一起更新"
        )


# =====================================================================
# 上面那条守的是「声明了 @register 但没被 import」。
# 下面这条守的是**反方向**，而且它是这两个方向里更危险的那个。
# =====================================================================
def _concrete_component_classes():
    """递归收集 ``src/components/`` 下所有**具体**的 Component 子类。"""
    from core.component import Component

    def walk(cls):
        for sub in cls.__subclasses__():
            yield sub
            yield from walk(sub)

    for cls in walk(Component):
        if not getattr(cls, "__module__", "").startswith("components"):
            continue
        # 抽象基类（例如 KLEstimator）本来就不该被注册 —— 它们实例化不了，
        # YAML 也引用不到，要求它们注册只会逼人写一个用不上的装饰器。
        if getattr(cls, "__abstractmethods__", frozenset()):
            continue
        yield cls


def test_every_concrete_component_class_carries_a_registry_key():
    """每个具体的组件类都必须带 ``@register``。

    为什么这条比前一条更重要：漏掉 ``@register`` 是**彻底静默**的。

    - 组件类写好了、行为也对，单元测试直接 ``MyLoss(...)`` 构造它，全绿；
    - 它只是不在注册表里，所以 YAML 里 ``type: my_loss`` 用不了；
    - 而 ``test_grad_flow`` / ``test_configs`` 这些**枚举注册表**的守卫
      根本看不到它 —— 它们少参数化一个用例，于是全部通过。

    也就是说，这个组件从未被任何守卫检查过，而所有测试都是绿的。
    这个仓库里已经真实发生过一次（``policy_gradient`` 写完后忘了加装饰器，
    三个守卫一个都没响）。所以把它变成一条会红的测试。

    「抽象类豁免」这条规则本身也有价值：它就是 ``KLEstimator`` 与
    ``PolicyGradientLoss`` 这类骨架可以和实现共处一地的原因。
    """
    from core.component import Component

    import components  # noqa: F401  触发扇出

    classes = sorted(_concrete_component_classes(), key=lambda c: c.__qualname__)
    assert classes, "没扫到任何具体组件类，本测试等于没跑"

    missing = [
        f"{cls.__module__}.{cls.__qualname__}"
        for cls in classes
        if getattr(cls, "_registry_key", None) is None
    ]
    assert missing == [], (
        "以下组件类没有 @register，因此无法被 YAML 引用，"
        "也不会被任何枚举注册表的守卫检查到：\n"
        + "\n".join(f"  - {item}" for item in missing)
        + "\n加上 @register(\"<category>\", \"<name>\") 即可。"
        "\n（如果它是有意为之的抽象基类，让它保持可抽象 —— "
        "不覆写全部 abstractmethod 的类会被自动豁免。）"
    )

    # 反向确认：真实算法组件确实在扫描范围内，而不是这条测试扫到了空集合。
    assert Component in Component.__mro__, "递归起点不对"
    assert any(
        cls._registry_key == ("loss", "ppo_clip") for cls in classes
    ), "扫描范围里没有 ppo_clip，说明递归没走到叶子"
