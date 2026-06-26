"""tool_schema.py - Tool Input/Output 类型化架构

每个工具都有严格的Input/Output Schema，malformed输入自动修复。
这是Agent与环境交互的唯一通道。
"""
from __future__ import annotations
from dataclasses import dataclass, field
from typing import Any, Callable, Optional


@dataclass
class ToolSchema:
    """工具Schema - 定义工具的输入输出契约"""
    name: str
    description: str
    input_schema: dict[str, Any]          # JSON Schema for input
    output_schema: Optional[dict[str, Any]] = None  # JSON Schema for output
    examples: list[dict] = field(default_factory=list)


@dataclass
class ToolCall:
    """模型产出的工具调用"""
    id: str
    name: str
    input: dict[str, Any]


@dataclass
class ToolResult:
    """工具执行结果"""
    tool_call_id: str
    output: Any
    is_error: bool = False
    persisted_path: Optional[str] = None  # 大输出持久化路径


@dataclass
class Tool:
    """完整工具定义 - Schema + Handler"""
    schema: ToolSchema
    handler: Callable[[dict], Any]
    requires_read_before: bool = False     # 如Edit需要先Read
    sandboxed: bool = True                 # 默认沙箱执行
    dangerous: bool = False                # 危险操作标记

    def execute(self, input_data: dict, repair: bool = True) -> ToolResult:
        """执行工具 - 自动验证+修复malformed输入"""
        # 1. 输入验证
        validated = self._validate_input(input_data, repair=repair)
        # 2. 执行handler
        try:
            output = self.handler(validated)
            return ToolResult(tool_call_id="", output=output)
        except Exception as e:
            return ToolResult(tool_call_id="", output=str(e), is_error=True)

    def _validate_input(self, input_data: dict, repair: bool = True) -> dict:
        """验证输入 - 可选修复malformed输入"""
        # TODO: 实现完整的JSON Schema验证+修复
        return input_data


# ========== 内置工具Schema定义 ==========
BUILTIN_TOOL_SCHEMAS = {
    "Read": ToolSchema(
        name="Read",
        description="Read file contents (text/image/pdf/notebook)",
        input_schema={
            "type": "object",
            "properties": {
                "file_path": {"type": "string"},
                "offset": {"type": "integer"},
                "limit": {"type": "integer"},
            },
            "required": ["file_path"],
        },
    ),
    "Write": ToolSchema(
        name="Write",
        description="Write/create file with absolute path",
        input_schema={
            "type": "object",
            "properties": {
                "file_path": {"type": "string"},
                "content": {"type": "string"},
            },
            "required": ["file_path", "content"],
        },
    ),
    "Edit": ToolSchema(
        name="Edit",
        description="Replace strings in files (old_string -> new_string)",
        input_schema={
            "type": "object",
            "properties": {
                "file_path": {"type": "string"},
                "old_string": {"type": "string"},
                "new_string": {"type": "string"},
                "replace_all": {"type": "boolean"},
            },
            "required": ["file_path", "old_string", "new_string"],
        },
    ),
    "Bash": ToolSchema(
        name="Bash",
        description="Execute shell command with optional sandbox",
        input_schema={
            "type": "object",
            "properties": {
                "command": {"type": "string"},
                "timeout": {"type": "integer"},
                "sandbox": {"type": "boolean"},
            },
            "required": ["command"],
        },
    ),
    "Grep": ToolSchema(
        name="Grep",
        description="Content search with regex (ripgrep-based)",
        input_schema={
            "type": "object",
            "properties": {
                "pattern": {"type": "string"},
                "path": {"type": "string"},
                "glob": {"type": "string"},
            },
            "required": ["pattern"],
        },
    ),
    "Glob": ToolSchema(
        name="Glob",
        description="Fast file pattern matching",
        input_schema={
            "type": "object",
            "properties": {
                "pattern": {"type": "string"},
                "path": {"type": "string"},
            },
            "required": ["pattern"],
        },
    ),
    "Agent": ToolSchema(
        name="Agent",
        description="Spawn sub-agent (up to 5 levels deep)",
        input_schema={
            "type": "object",
            "properties": {
                "prompt": {"type": "string"},
                "subagent_type": {"type": "string"},
                "model": {"type": "string"},
                "isolation": {"type": "string"},
                "run_in_background": {"type": "boolean"},
            },
            "required": ["prompt"],
        },
    ),
}
