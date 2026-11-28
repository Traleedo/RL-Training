from __future__ import annotations

import enum
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any

from pydantic import BaseModel, Field

__all__ = [
    "OpenAIFunctionPropertySchema",
    "OpenAIFunctionParametersSchema",
    "OpenAIFunctionSchema",
    "OpenAIFunctionToolSchema",
    "BaseTool",
    "ToolResult",
    "ToolStatus",
]


#learned from verl
class OpenAIFunctionPropertySchema(BaseModel):
    """单个参数的 schema（OpenAI 格式）。"""

    type: str | list[str]
    description: str | None = None
    enum: list[Any] | None = None


class OpenAIFunctionParametersSchema(BaseModel):
    """工具参数整体的 schema（JSON Schema 的 ``object`` 部分）。"""

    type: str
    properties: dict[str, OpenAIFunctionPropertySchema]
    required: list[str] = Field(default_factory=list)


class OpenAIFunctionSchema(BaseModel):
    """单个函数的 schema。"""

    name: str
    description: str
    parameters: OpenAIFunctionParametersSchema = Field(
        default_factory=lambda: OpenAIFunctionParametersSchema(
            type="object", properties={}, required=[]
        )
    )
    strict: bool = False


class OpenAIFunctionToolSchema(BaseModel):
    """发给模型的完整工具 schema（``{"type": "function", "function": {...}}``）。"""

    type: str
    function: OpenAIFunctionSchema


# =====================================================================
# 执行结果
# =====================================================================
class ToolStatus(str, enum.Enum):
    """``ToolResult`` 的分类，调用方据此决定继续、回话还是丢弃轨迹。"""

    OK = "ok"                  # 正常执行（含模型代码自己报错 —— 那是训练信号）
    NO_CALL = "no_call"        # 模型没发工具调用 → 轨迹自然结束
    BAD_PARAMS = "bad_params"  # 参数缺失/类型错；错误文本回给模型自我修正
    TIMEOUT = "timeout"        # 沙箱执行超时；同样可归因给模型
    INFRA = "infra"            # 重试后仍失败 → 调用方丢弃轨迹，不进 reward


@dataclass(frozen=True)
class ToolResult:
    """工具单次执行的结果。

    三个字段的分工：
      - ``text``    拼回 tool message，模型下一轮能看到（必须已截断/脱敏）
      - ``reward``  per-call 奖励；outcome-only 阶段恒 0.0，做 turn-level
        reward（惩罚超时调用、奖励一次通过）时才填，``calc_reward`` 不用动
      - ``metrics`` 进训练日志聚合，排查问题时的唯一线索
    """

    text: str
    reward: float = 0.0
    status: ToolStatus = ToolStatus.OK
    metrics: dict[str, float] = field(default_factory=dict)

    @property
    def usable(self) -> bool:
        """``False`` 时该轨迹不应参与训练（基础设施失败，不是模型错误）。"""
        return self.status is not ToolStatus.INFRA


# =====================================================================
# 基类
# =====================================================================
class BaseTool(ABC):
    """所有工具的基类。

    子类约定：
      - ``execute`` 永不抛异常；``parameters`` 视为不可信输入，参数错误返回
        ``ToolResult(status=BAD_PARAMS)`` 并把可读的错误说明放进 ``text``
      - ``create`` / ``release`` 无状态工具不必覆写（默认 no-op），有状态工具
        （领容器、延续文件）覆写并保证幂等
    """

    def __init__(
        self,
        name: str,
        tool_schema: OpenAIFunctionToolSchema | None = None,
        description: str = "",
    ) -> None:
        self.name = name
        self.description = description
        self.tool_schema = tool_schema
        if tool_schema is None:
            # 子类不传 schema 时必须自己覆写 get_openai_schema()
            self.tool_schema = self.get_openai_schema()
        if self.tool_schema is None:
            raise ValueError(
                f"工具 {type(self).__name__} 既没有传入 tool_schema，"
                f"也没有覆写 get_openai_schema()。二选一。"
            )

    def get_openai_schema(self) -> OpenAIFunctionToolSchema:
        """返回发给模型的 schema。默认返回构造时传入的那份；无状态工具通常这样够用。"""
        if self.tool_schema is None:
            raise ValueError(
                f"工具 {type(self).__name__} 没有可用的 schema："
                f"构造时未传 tool_schema，且未覆写 get_openai_schema()。"
            )
        return self.tool_schema

    # ---- 生命周期：per-trajectory。默认 no-op（无状态工具的最常见实现）----
    async def create(self, instance_id: str, **kwargs) -> None:
        """进 rollout 前调用（领容器 / 建会话）。必须幂等。"""

    async def release(self, instance_id: str, **kwargs) -> None:
        """轨迹结束/失败/超长截断时调用（调用方用 try/finally 保证）。必须幂等。"""

    # ---- 执行 ----
    @abstractmethod
    async def execute(
        self, instance_id: str, parameters: dict[str, Any], **kwargs
    ) -> ToolResult:
        """执行一次工具调用。``parameters`` 来自模型输出的 JSON 解析，永远不可信。"""
        raise NotImplementedError

    async def calc_reward(self, instance_id: str, **kwargs) -> float:
        """轨迹级奖励（verl 同名钩子）。outcome-only 阶段由 scorer 负责，默认 0。

        只有做 turn-level / 过程奖励时才覆写它；执行过程中的 per-call reward
        走 ``ToolResult.reward``，两者不要混用。
        """
        return 0.0
