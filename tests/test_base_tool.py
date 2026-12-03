"""``core.base_tool`` 契约测试。

重点不是功能（工具实现是用户写的），而是**契约**：
  - schema 形状必须能被 OpenAI function calling / Hermes / Qwen 模板吃
  - create / release 幂等（调用方会无脑 try/finally）
  - ``build("tool", cfg)`` 构造路径与其它 category 一致
"""

from __future__ import annotations

import asyncio

import pytest

from core.base_tool import (
    BaseTool,
    OpenAIFunctionToolSchema,
    ToolResult,
    ToolStatus,
)
from core.registry import build, is_registered, register


def _schema(name: str) -> dict:
    return {
        "type": "function",
        "function": {
            "name": name,
            "description": "unit test tool",
            "parameters": {
                "type": "object",
                "properties": {
                    "x": {"type": "string", "description": "an arg"},
                },
                "required": ["x"],
            },
        },
    }


@register("tool", "unit_dummy_tool")
class DummyTool(BaseTool):
    """无状态工具的标准写法：构造时给 schema，或覆写 get_openai_schema()。"""

    def __init__(self, **kwargs) -> None:
        super().__init__("unit_dummy_tool", description="unit test tool")
        self.created: list[str] = []
        self.released: list[str] = []

    def get_openai_schema(self):
        # 基类在 tool_schema=None 时会回调到这里 —— 覆写它是「构造时传 schema」
        # 之外的另一条正路（schema 逻辑复杂、想延迟构建时用这条）。
        return OpenAIFunctionToolSchema(**_schema("unit_dummy_tool"))

    async def execute(self, instance_id: str, parameters: dict, **kwargs) -> ToolResult:
        if "x" not in parameters:
            return ToolResult(
                text="Error: missing required parameter 'x'",
                status=ToolStatus.BAD_PARAMS,
                metrics={"bad": 1},
            )
        return ToolResult(text=f"got {parameters['x']}")


# ---- schema 形状 ------------------------------------------------------

def test_schema_shape_is_openai_function_calling():
    tool = build("tool", {"type": "unit_dummy_tool"})
    schema = tool.get_openai_schema()
    assert schema.type == "function"
    assert schema.function.name == "unit_dummy_tool"
    assert schema.function.description == "unit test tool"
    assert schema.function.parameters.properties["x"].type == "string"
    assert schema.function.parameters.required == ["x"]
    # pydantic 模型要能无损序列化（发给模型前会 render 进 chat template）
    dumped = schema.model_dump()
    assert dumped["function"]["parameters"]["properties"]["x"]["type"] == "string"


def test_schema_missing_raises_with_hint():
    class NoSchemaTool(BaseTool):
        async def execute(self, instance_id, parameters, **kwargs):
            return ToolResult(text="")

    with pytest.raises(ValueError, match="get_openai_schema"):
        NoSchemaTool("no_schema_tool")


# ---- registry 构造路径 ------------------------------------------------

def test_tool_category_registered_and_buildable():
    assert is_registered("tool", "unit_dummy_tool")
    tool = build("tool", "unit_dummy_tool")
    assert isinstance(tool, BaseTool)
    assert tool.name == "unit_dummy_tool"


# ---- 生命周期 ----------------------------------------------------------

def test_create_release_idempotent_by_default():
    tool = build("tool", "unit_dummy_tool")
    # 调用方会对每条轨迹无脑 try/finally：连调两次不能炸
    asyncio.run(tool.create("0/0"))
    asyncio.run(tool.create("0/0"))
    asyncio.run(tool.release("0/0"))
    asyncio.run(tool.release("0/0"))


# ---- execute 契约 -------------------------------------------------------

def test_execute_returns_result_never_raises_on_bad_params():
    tool = build("tool", "unit_dummy_tool")
    result = asyncio.run(tool.execute("0/0", {}))
    assert result.status is ToolStatus.BAD_PARAMS
    assert "x" in result.text          # 错误说明要能被模型读懂
    assert result.usable               # 参数错误是模型错误，轨迹仍可训练


def test_tool_result_usable_semantics():
    assert ToolResult(text="x").usable
    assert ToolResult(text="x", status=ToolStatus.TIMEOUT).usable
    assert not ToolResult(text="x", status=ToolStatus.INFRA).usable


def test_base_tool_is_abstract():
    with pytest.raises(TypeError):
        BaseTool("abstract")           # type: ignore[abstract]
