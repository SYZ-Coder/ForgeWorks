"""agent_loop.py - Agent Loop引擎 (核心ReAct循环)

在每个关键节点插入事件Hook, 使简单ReAct循环变成可编程运行时框架。

这是把ReAct、Hierarchical、Event-driven三者融合的关键:
不是简单循环, 而是在循环每个节点插入Hook。
"""
from __future__ import annotations
import uuid
from dataclasses import dataclass
from typing import Optional, TYPE_CHECKING

from .hook_system import HookSystem
from .permission import PermissionSystem
from .compaction import CompactionEngine
from ..models.tool_schema import ToolCall, ToolResult
from ..models.hook_schema import HookInput, HookEvent, PermissionDecision
from ..models.permission_schema import RuleAction

if TYPE_CHECKING:
    from ..sdk.session import Session


@dataclass
class AgentResult:
    """Agent Loop执行结果"""
    output: str
    tool_calls_made: int = 0
    stop_hook_fired: int = 0
    compacted: bool = False
    error: Optional[str] = None


class AgentLoop:
    """核心ReAct循环引擎 - 在每个关键节点插入Hook

    流程:
        [用户输入] → UserPromptSubmit Hook
        → [LLM API调用] (streaming)
        → [响应解析] → 文本 + tool_use块
        → 每个tool_use:
            Permission评估 → PreToolUse Hook → 工具执行 → PostToolUse Hook
        → 如果有tool_use → 继续循环
        → 如果纯文本 → Stop Hook (可block强制继续)
        → 上下文压缩检查 → PreCompact Hook
    """

    def __init__(
        self,
        hooks: HookSystem,
        permission: PermissionSystem,
        compaction: CompactionEngine,
        model_adapter=None,
        tool_registry=None,
        max_turns: int = 100,
        max_stop_hook_blocks: int = 8,  # 运行时级Stop Hook block上限
    ):
        self.hooks = hooks
        self.permission = permission
        self.compaction = compaction
        self.model_adapter = model_adapter
        self.tool_registry = tool_registry
        self.max_turns = max_turns
        self.max_stop_hook_blocks = max_stop_hook_blocks

    def run(self, prompt: str, session: "Session") -> AgentResult:
        """运行Agent Loop - 主入口"""
        turn_count = 0
        stop_block_count = 0
        tool_calls_made = 0
        compacted = False
        current_prompt = prompt

        while turn_count < self.max_turns:
            turn_count += 1

            # ========== Phase 1: UserPromptSubmit Hook ==========
            # 可注入上下文/验证/阻止
            ups_input = HookInput(
                session_id=session.id,
                cwd=session.cwd,
                user_prompt=current_prompt,
            )
            ups_result = self.hooks.fire(HookEvent.USER_PROMPT_SUBMIT.value, ups_input)
            # 合并注入的上下文
            extra_context = "\n".join(ups_result.additional_contexts) if ups_result.additional_contexts else ""

            # 检查上下文是否需要压缩
            if self.compaction.should_compact(session):
                try:
                    compact_info = self.compaction.compact(session, self.hooks)
                    compacted = compact_info.get("compacted", False)
                except Exception:
                    pass  # 压缩失败不阻断流程

            # ========== Phase 2: LLM API调用 (streaming) ==========
            full_prompt = current_prompt
            if extra_context:
                full_prompt = f"{extra_context}\n\n{current_prompt}"

            if self.model_adapter:
                response = self.model_adapter.call(session, full_prompt, {})
            else:
                response = {"content": f"[No model adapter] {full_prompt[:100]}", "tool_calls": []}

            # ========== Phase 3: 解析tool_use块 ==========
            tool_calls = response.get("tool_calls", [])
            session.add_message("assistant", response.get("content", ""))

            if tool_calls:
                # ========== 每个tool_use: Permission → PreToolUse → 执行 → PostToolUse ==========
                for tc_data in tool_calls:
                    tool_call = ToolCall(
                        id=tc_data.get("id", str(uuid.uuid4())),
                        name=tc_data["name"],
                        input=tc_data.get("input", {}),
                    )

                    # Phase 3a: Permission评估
                    perm_decision = self.permission.evaluate(tool_call)
                    if perm_decision.action == RuleAction.DENY:
                        # 拒绝: 反馈给模型
                        session.add_message("tool", {
                            "tool_call_id": tool_call.id,
                            "is_error": True,
                            "output": f"Permission denied: {perm_decision.reason}",
                        })
                        continue
                    if perm_decision.action == RuleAction.ASK:
                        # 询问用户 (生产环境应弹确认框)
                        # 这里简化为允许
                        pass

                    # Phase 3b: PreToolUse Hook
                    pretu_input = HookInput(
                        session_id=session.id,
                        cwd=session.cwd,
                        tool_name=tool_call.name,
                        tool_input=tool_call.input,
                    )
                    pretu_result = self.hooks.fire(HookEvent.PRE_TOOL_USE.value, pretu_input)

                    # Hook可修改工具输入
                    if pretu_result.updated_input:
                        tool_call.input = pretu_result.updated_input

                    # Hook可阻止工具执行
                    if pretu_result.permission_decision == PermissionDecision.DENY:
                        session.add_message("tool", {
                            "tool_call_id": tool_call.id,
                            "is_error": True,
                            "output": "\n".join(pretu_result.system_messages) or "Blocked by hook",
                        })
                        continue

                    # Phase 3c: 工具执行
                    result = self._execute_tool(tool_call)

                    # Phase 3d: PostToolUse Hook (可asyncRewake)
                    postu_input = HookInput(
                        session_id=session.id,
                        cwd=session.cwd,
                        tool_name=tool_call.name,
                        tool_input=tool_call.input,
                        tool_response=result.output,
                    )
                    # fire PostToolUse; asyncRewake (re-inject result as context) is a TODO
                    self.hooks.fire(HookEvent.POST_TOOL_USE.value, postu_input)

                    # asyncRewake: PostToolUse发现新问题, 重新唤醒Agent
                    # (简化处理: 记录后注入additional_context)

                    session.add_message("tool", {
                        "tool_call_id": tool_call.id,
                        "output": result.output,
                        "is_error": result.is_error,
                    })
                    tool_calls_made += 1

                # 有tool_use → 继续循环(让模型处理结果)
                continue

            # ========== Phase 4: Stop评估 ==========
            # 模型只产出文本(无tool_use), 想停止
            stop_input = HookInput(
                session_id=session.id,
                cwd=session.cwd,
                stop_hook_active=(stop_block_count >= self.max_stop_hook_blocks),
            )
            self.hooks.reset_stop_count()
            stop_result = self.hooks.fire(HookEvent.STOP.value, stop_input)

            if stop_result.stop_decision and stop_result.stop_reason:
                # block: 强制继续, reason注入为新prompt
                stop_block_count += 1
                if stop_block_count >= self.max_stop_hook_blocks:
                    # 达到运行时上限, 强制结束
                    break
                current_prompt = stop_result.stop_reason
                continue
            else:
                # approve: 正常结束
                break

        return AgentResult(
            output=response.get("content", "") if response else "",
            tool_calls_made=tool_calls_made,
            stop_hook_fired=stop_block_count,
            compacted=compacted,
        )

    def _execute_tool(self, tool_call: ToolCall) -> ToolResult:
        """执行单个工具调用"""
        if not self.tool_registry:
            return ToolResult(tool_call_id=tool_call.id,
                              output="No tool registry configured", is_error=True)
        try:
            return self.tool_registry.execute(tool_call)
        except Exception as e:
            return ToolResult(tool_call_id=tool_call.id, output=str(e), is_error=True)
