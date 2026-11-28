"""数据层 —— 三层管道：

- ``sources``（L1）：任何来源 → ``list[dict]``，不理解字段语义；
- ``data_utils``（L2）：TRL 格式归一 + 任务过滤链 + token 边界；
- ``datasets``（L3 offline）/ ``prompts``（L3 online）：两条消费路径。

与 ``components/`` 分开，是因为这里的实现要**读文件**（IO）。
``components/`` 是「纯逻辑、只依赖 core」的那一层，把读盘混进去会让
「任意组件都能被拔掉换成另一个」这条不变量变得含糊。

这里的实现同样是**注册的唯一扇出点**：新增一个数据集后端，除了写文件和加
``@register("dataset", ...)``，还必须在这个文件里 import 它。忘了的症状与
``components/`` 完全一样：报错说「未注册 xxx」而文件明明存在。
"""

from __future__ import annotations

import data.datasets  # noqa: F401  触发 sft / preference（及旧名别名）的注册
import data.prompts  # noqa: F401  RL 的 prompt 池（不注册组件，但保持导出一致）

__all__ = ["datasets", "prompts", "sources", "data_utils"]
