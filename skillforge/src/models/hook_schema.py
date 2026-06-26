"""hook_schema.py - Hook I/O 协议

9个生命周期事件 + matcher/if双层过滤 + asyncRewake异步唤醒。
"""
from __future__ import annotations
from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Optional


class HookEvent(str, Enum):
    """9个生命周期事件"""
    PRE_TOOL_USE = "PreToolUse"
    POST_TOOL_USE = "PostToolUse"
    STOP = "Stop"
    SUBAGENT_STOP = "SubagentStop"
    USER_PROMPT_SUBMIT = "UserPromptSubmit"
    SESSION_START = "SessionStart"
    SESSION_END = "SessionEnd"
    PRE_COMPACT = "PreCompact"
    NOTIFICATION = "Notification"


class HookType(str, Enum):
    """两种Hook类型"""
    COMMAND = "command"   # bash脚本: exit 0=通过, exit 2=阻止+反馈
    PROMPT = "prompt"     # LLM驱动推理: 更灵活


class PermissionDecision(str, Enum):
    """Hook返回的权限决策"""
    ALLOW = "allow"
    DENY = "deny"
    ASK = "ask"


class StopDecision(str, Enum):
    """Stop Hook的决策"""
    APPROVE = "approve"   # 允许结束
    BLOCK = "block"       # 强制继续(reason注入为新prompt)


@dataclass
class HookConfig:
    """单个Hook配置"""
    type: HookType
    command: Optional[str] = None       # command类型: bash命令
    prompt: Optional[str] = None        # prompt类型: LLM提示
    timeout: int = 60
    matcher: str = "*"                 # 工具名过滤: "Edit|Write" or "*" or regex
    if_condition: Optional[str] = None # 工具参数过滤: "Bash(git commit:*)"
    async_rewake: bool = False         # 异步唤醒Agent
    rewake_message: Optional[str] = None
    rewake_summary: Optional[str] = None
    continue_on_block: bool = False    # 阻止时不终止turn


@dataclass
class HookInput:
    """Hook stdin输入 - 按事件类型enrichment"""
    session_id: str
    cwd: str
    transcript_path: Optional[str] = None
    hook_event_name: str = ""
    # PreToolUse/PostToolUse
    tool_name: Optional[str] = None
    tool_input: Optional[dict] = None
    tool_response: Optional[Any] = None  # PostToolUse only
    # Stop
    stop_hook_active: bool = False
    reason: Optional[str] = None
    # UserPromptSubmit
    user_prompt: Optional[str] = None


@dataclass
class HookOutput:
    """Hook stdout输出"""
    permission_decision: Optional[PermissionDecision] = None
    updated_input: Optional[dict] = None           # 修改工具输入
    additional_context: Optional[str] = None        # 注入到下一turn
    system_message: Optional[str] = None
    decision: Optional[StopDecision] = None        # Stop Hook决策
    reason: Optional[str] = None                   # block时的注入prompt
    reload_skills: bool = False


@dataclass
class HookResult:
    """合并后的Hook结果"""
    permission_decision: PermissionDecision = PermissionDecision.ALLOW
    updated_input: Optional[dict] = None
    additional_contexts: list[str] = field(default_factory=list)
    system_messages: list[str] = field(default_factory=list)
    stop_decision: Optional[StopDecision] = None
    stop_reason: Optional[str] = None
    async_rewake: bool = False
    rewake_message: Optional[str] = None
    rewake_summary: Optional[str] = None
    reload_skills: bool = False
    blocked: bool = False
    block_feedback: Optional[str] = None

    def merge(self, other: "HookOutput", config: HookConfig):
        """合并Hook输出 - deny/block优先"""
        if other.permission_decision == PermissionDecision.DENY:
            self.permission_decision = PermissionDecision.DENY
        elif (other.permission_decision == PermissionDecision.ASK
              and self.permission_decision != PermissionDecision.DENY):
            self.permission_decision = PermissionDecision.ASK

        if other.updated_input:
            self.updated_input = other.updated_input
        if other.additional_context:
            self.additional_contexts.append(other.additional_context)
        if other.system_message:
            self.system_messages.append(other.system_message)
        if other.decision == StopDecision.BLOCK:
            self.stop_decision = StopDecision.BLOCK
            self.stop_reason = other.reason
        if config.async_rewake:
            self.async_rewake = True
            self.rewake_message = config.rewake_message
            self.rewake_summary = config.rewake_summary
        if other.reload_skills:
            self.reload_skills = True
