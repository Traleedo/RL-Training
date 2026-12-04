"""分层检查：``components/`` 不许横跨到别的子包，也不许反向依赖 ``engine/``。

为什么值得用测试守住
--------------------
``components/`` 是「纯逻辑、可插拔」的那一层。它一旦开始横向 import，
组件之间就不再独立：你可以单独启用 ``losses/`` 而关掉 ``processors/`` 这件事
就不成立了，YAML 的模块化随之失效。

这类耦合是**渐进**形成的 —— 某次「就 import 一下那个常量」不会有人反对，
半年后 components 变成一团。所以把它变成一条会红的测试，比写在文档里有效。

反向依赖 ``engine`` 更严重：``engine`` 依赖 ``components``（它要 build 它们），
反向依赖就成了循环。而且组件一旦知道自己活在哪个 trainer 里，
「组件只依赖 Batch」这个契约就破了。
"""

from __future__ import annotations

import ast
import sys
from pathlib import Path

import pytest

SRC = Path(__file__).resolve().parent.parent / "src"
COMPONENTS = SRC / "components"

#: 允许从 components 里 import 的顶层包
#:
#: 这份清单管的是**第三方依赖**那一条轴，与「不许横向 import 兄弟子包 / 不许
#: 反向 import engine」是两件事（后两条由下面两个测试单独守）。
#: ``swanlab`` 与 ``omegaconf`` / ``transformers`` 同类：日志后端的可选依赖，
#: 且是**函数体内**的惰性 import（没装时降级为 no-op），不构成 components 之间
#: 的耦合。
#:
#: ``math_verify`` / ``latex2sympy2_extended`` 是可验证奖励（数学答案判定）
#: 的解析器，同样只在 scorer 内部惰性 import；不用该 scorer 时不需要安装。
ALLOWED_PREFIXES = (
    "core", "models", "torch", "numpy", "omegaconf", "transformers", "swanlab",
    "math_verify", "latex2sympy2_extended",
)

#: 明确禁止的（反向依赖）
FORBIDDEN_PREFIXES = ("engine",)


def component_files() -> list[Path]:
    return sorted(p for p in COMPONENTS.rglob("*.py"))


def imported_modules(path: Path) -> list[tuple[str, int]]:
    """返回文件里出现的 (被 import 的模块名, 行号)。"""
    tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    found: list[tuple[str, int]] = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            found.extend((alias.name, node.lineno) for alias in node.names)
        elif isinstance(node, ast.ImportFrom):
            if node.level:
                # 相对 import：补成绝对名，方便统一判断
                found.append(("." * node.level + (node.module or ""), node.lineno))
            elif node.module:
                found.append((node.module, node.lineno))
    return found


def test_components_directory_is_not_empty():
    assert component_files(), "没扫到任何组件文件，本测试等于没跑"


@pytest.mark.parametrize("path", component_files(), ids=lambda p: str(p.name))
def test_component_does_not_import_engine(path: Path):
    """反向依赖会让 engine <-> components 成环。"""
    for module, lineno in imported_modules(path):
        for prefix in FORBIDDEN_PREFIXES:
            assert not module.startswith(prefix), (
                f"{path.relative_to(SRC)}:{lineno} 反向 import 了 {module!r}。\n"
                f"engine 依赖 components，反向依赖会成环；"
                f"而且组件一旦知道自己活在哪个 trainer 里，"
                f"「组件只依赖 Batch」这条契约就破了。"
            )


@pytest.mark.parametrize("path", component_files(), ids=lambda p: str(p.name))
def test_component_does_not_cross_import_sibling_subpackage(path: Path):
    """``components/losses/`` 里的文件不许 import ``components.processors``。

    同子包内部（例如 ``losses/__init__.py`` import ``losses/ppo_clip.py``）是允许的。
    """
    relative = path.relative_to(COMPONENTS)
    own_subpackage = relative.parts[0] if len(relative.parts) > 1 else None

    for module, lineno in imported_modules(path):
        if not module.startswith("components."):
            continue
        target = module.split(".")[1]
        if own_subpackage is None or target != own_subpackage:
            pytest.fail(
                f"{path.relative_to(SRC)}:{lineno} 横向 import 了 {module!r}。\n"
                f"components 的各个子包必须互相独立 —— 一旦开始横向 import，"
                f"「单独启用 losses 而关掉 processors」就不再成立，"
                f"YAML 的模块化会跟着失效。\n"
                f"共享逻辑请下沉到 core/。"
            )


@pytest.mark.parametrize("path", component_files(), ids=lambda p: str(p.name))
def test_component_only_depends_on_allowed_prefixes(path: Path):
    """组件层的依赖面要窄：core / models / 三方库，没有别的。"""
    relative = path.relative_to(COMPONENTS)
    own_subpackage = relative.parts[0] if len(relative.parts) > 1 else None

    for module, lineno in imported_modules(path):
        root = module.split(".")[0]
        if own_subpackage and module.startswith(f"components.{own_subpackage}"):
            continue
        allowed = (
            root in ALLOWED_PREFIXES
            or root in sys.stdlib_module_names
            or root == "components"       # 顶层扇出 `from components import ...`
        )
        assert allowed, (
            f"{path.relative_to(SRC)}:{lineno} import 了 {module!r}，"
            f"不在允许清单 {ALLOWED_PREFIXES}（及标准库）内"
        )
