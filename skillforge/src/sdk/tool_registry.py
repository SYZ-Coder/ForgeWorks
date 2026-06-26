"""tool_registry.py - 工具注册与调用

Agent与环境交互的唯一通道。每个工具有严格Input/Output Schema。
"""
from __future__ import annotations
from typing import Callable

from ..models.tool_schema import Tool, ToolCall, ToolResult, ToolSchema, BUILTIN_TOOL_SCHEMAS


class ToolRegistry:
    """工具注册表 - 管理工具发现、注册、执行"""

    def __init__(self):
        self.tools: dict[str, Tool] = {}
        self._register_builtins()

    def register(self, tool: Tool):
        """注册工具"""
        self.tools[tool.schema.name] = tool

    def register_handler(self, name: str, schema: ToolSchema, handler: Callable,
                          requires_read_before: bool = False,
                          sandboxed: bool = True, dangerous: bool = False):
        """便捷注册: schema + handler"""
        self.tools[name] = Tool(
            schema=schema, handler=handler,
            requires_read_before=requires_read_before,
            sandboxed=sandboxed, dangerous=dangerous,
        )

    def execute(self, tool_call: ToolCall) -> ToolResult:
        """执行工具调用"""
        tool = self.tools.get(tool_call.name)
        if not tool:
            return ToolResult(
                tool_call_id=tool_call.id,
                output=f"Unknown tool: {tool_call.name}",
                is_error=True,
            )
        result = tool.execute(tool_call.input)
        result.tool_call_id = tool_call.id
        return result

    def get_schemas(self) -> list[ToolSchema]:
        """获取所有工具Schema (用于发送给模型)"""
        return [t.schema for t in self.tools.values()]

    def has_tool(self, name: str) -> bool:
        return name in self.tools

    def _register_builtins(self):
        """注册内置工具Schema (handler为占位)"""
        for name, schema in BUILTIN_TOOL_SCHEMAS.items():
            self.tools[name] = Tool(
                schema=schema,
                handler=lambda inp, n=name: f"[{n}] executed with {inp}",
                requires_read_before=(name == "Edit"),
                sandboxed=(name == "Bash"),
            )
