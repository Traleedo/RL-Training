"""具体工具实现。

扇出 import 放在这里：``components.tools`` 一被 import，所有工具就完成注册 ——
与其它子包的约定一致。``rollout.type: tool_agent`` 里写的 ``tools: [{type: ...}]``
正是靠这条注册路径被 ``build("tool", cfg)`` 构造出来的。

工具不进 ``plan_assembly``：它们由 rollout 引擎按配置持有并驱动，不参与 Batch
字段依赖推导。见 ``core/base_tool.py`` 的说明。
"""

from __future__ import annotations

from components.tools.python_exec import PythonExecTool

__all__ = ["PythonExecTool"]
