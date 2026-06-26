"""compaction.py - 上下文压缩引擎

异步反应式压缩 + 防抖 + fallback + PreCompact Hook。
"""
from __future__ import annotations
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from ..sdk.session import Session


class CompactionThrashError(Exception):
    """连续3次压缩仍超限 - 报错而非无限循环"""


class CompactionEngine:
    """上下文压缩引擎 - 防抖+fallback+PreCompact Hook"""

    def __init__(self, threshold: float = 0.8, max_attempts: int = 3,
                 fallback_chain=None):
        self.threshold = threshold            # 80%触发压缩
        self.max_attempts = max_attempts      # 连续3次失败/超限→报错
        self.fallback_chain = fallback_chain  # 压缩用fallback模型链
        self._consecutive_compactions = 0     # 防抖计数

    def should_compact(self, session: "Session") -> bool:
        """检查是否需要压缩"""
        return session.context_usage() > self.threshold

    def compact(self, session: "Session", hooks=None) -> dict:
        """压缩对话历史

        流程:
            1. PreCompact Hook: 注入需保留的关键信息
            2. 防抖检查: 连续3次仍超限→报错
            3. 使用fallback模型链做压缩
            4. 替换对话历史为压缩摘要
            5. PostCompact Hook
        """
        # Phase 1: PreCompact Hook - 可注入需保留的关键信息
        preserve_keys = []
        if hooks:
            from ..models.hook_schema import HookInput, HookEvent
            hook_input = HookInput(
                session_id=session.id,
                cwd=session.cwd,
                hook_event_name=HookEvent.PRE_COMPACT.value,
            )
            result = hooks.fire(HookEvent.PRE_COMPACT.value, hook_input)
            if result.additional_contexts:
                preserve_keys = result.additional_contexts

        # Phase 2: 防抖检查 - 防止无限循环烧API
        self._consecutive_compactions += 1
        if self._consecutive_compactions > self.max_attempts:
            raise CompactionThrashError(
                f"Context cannot be reduced after {self.max_attempts} attempts. "
                "Manual intervention required."
            )

        # Phase 3: 压缩对话历史
        history = session.conversation_history
        if not history:
            return {"compacted": False}

        # 使用fallback模型链做压缩 (或简单截断)
        summary = self._summarize(history, preserve_keys)

        # Phase 4: 替换对话历史
        original_len = len(history)
        session.replace_history_with_summary(summary)
        session.compaction_count += 1

        # 检查是否仍超限 - 如果是则增加防抖计数
        if session.context_usage() > self.threshold:
            # 仍超限, 下次会继续计数
            pass
        else:
            # 压缩成功, 重置防抖计数
            self._consecutive_compactions = 0

        # Phase 5: PostCompact Hook
        if hooks:
            from ..models.hook_schema import HookEvent
            hook_input.hook_event_name = "PostCompact"
            hooks.fire("PostCompact", hook_input)

        return {
            "compacted": True,
            "original_messages": original_len,
            "summary_messages": len(session.conversation_history),
            "compaction_count": session.compaction_count,
        }

    def _summarize(self, history: list[dict], preserve_keys: list[str]) -> list[dict]:
        """压缩对话历史为摘要

        生产环境应用LLM做语义压缩。
        这里实现简单的策略:
            - 保留最近N条消息
            - 保留system消息和关键决策
            - 早期消息合并为摘要
        """
        if len(history) <= 10:
            return history

        # 保留前2条(system/初始) + 最近8条
        preserved = []

        # 保留system消息
        for msg in history[:2]:
            if msg.get("role") == "system":
                preserved.append(msg)

        # 中间消息合并为摘要
        middle = history[2:-8]
        if middle:
            summary_text = self._build_summary(middle, preserve_keys)
            preserved.append({
                "role": "system",
                "content": f"[Compacted History]\n{summary_text}",
            })

        # 保留最近8条
        preserved.extend(history[-8:])
        return preserved

    def _build_summary(self, messages: list[dict], preserve_keys: list[str]) -> str:
        """构建历史摘要"""
        summary_lines = []
        for msg in messages:
            role = msg.get("role", "unknown")
            content = str(msg.get("content", ""))[:200]  # 截断长内容
            summary_lines.append(f"- [{role}]: {content}...")

        if preserve_keys:
            summary_lines.append("\nPreserved keys:")
            for key in preserve_keys[:500]:
                summary_lines.append(f"  - {key}")

        return "\n".join(summary_lines)
