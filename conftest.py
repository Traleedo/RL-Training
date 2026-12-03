"""把 ``src`` 放进 import 路径。

本项目把 ``src/`` 当作源码根，于是 ``core`` / ``components`` / ``models`` / ``engine``
是顶层包，可以 ``from core import ...``。这个 conftest 让 pytest 无需安装即可导入。

（放在仓库根目录，pytest 会自动加载它。）
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SRC = ROOT / "src"

for path in (str(SRC), str(ROOT)):
    if path not in sys.path:
        sys.path.insert(0, path)

# 提前 import，触发组件注册。
#
# 放在这里而不是各个测试文件里，是因为注册表是全局的，而**收集阶段**就会用到它：
# tests/test_grad_flow.py 用 @pytest.mark.parametrize 枚举全部 loss term，
# 那个表达式在模块 import 时就求值了。如果注册要等到某个测试函数运行时才发生，
# 结果就取决于 pytest 的文件遍历顺序 —— 一种会随文件名变化而时灵时不灵的测试。
#
# 三条 import 缺一不可，而且缺了会**静默通过**：
#
# - tests.fixtures 注册 fixture_* 组件；
# - components 注册 src/components/ 下的真实实现；
# - data 注册 src/data/ 下的数据集后端。
#
# 三个包与 engine.trainer.ensure_components_registered() 里的那两句是**同一件事**
# 的两个入口（一个给 pytest，一个给运行时）。只改一处的话，报错会是
# 「未注册 xxx」而文件明明存在 —— 那种错误会浪费掉半小时。
#
# 少了后者时，test_grad_flow.py 只会参数化 fixture_*，真实 loss term 一个都不检查，
# 测试全绿但等于没跑。这不是假设 —— 这个文件最初就漏了 components，
# 于是 ppo_clip / value_loss / kl_penalty 三个真实损失项在 179 个通过的测试里
# 一次都没有被检查过梯度。
import components  # noqa: E402,F401
import data  # noqa: E402,F401
import tests.fixtures  # noqa: E402,F401
