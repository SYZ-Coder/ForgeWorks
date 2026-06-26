"""session.py - 会话管理API

SkillForge会话 - 管理上下文、状态、历史。
"""
from __future__ import annotations
import uuid
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any


@dataclass
class SessionConfig:
    """会话配置"""
    working_directory: str = "."
    context_window: int = 200_000          # 200K or 1M for extended
    permission_mode: str = "default"
    model: str = "sonnet"
    provider: str = "anthropic"
    enable_cache: bool = True
    fallback_models: list[str] = field(default_factory=list)
    compaction_threshold: float = 0.8
    max_stop_hook_firings: int = 3
    skill_budget_pct: float = 0.02
    tool_search_threshold: float = 0.10


class Session:
    """SkillForge会话 - 管理上下文、状态、历史"""

    def __init__(self, config: SessionConfig):
        self.id = str(uuid.uuid4())
        self.config = config
        self.conversation_history: list[dict] = []
        self.loaded_skills: dict[str, Any] = {}
        self.loaded_tools: dict[str, Any] = {}
        self.compaction_count = 0
        self.cwd = config.working_directory
        self.worktree = None
        self.state: dict[str, Any] = {}       # 自由状态存储
        self._token_count = 0

    def context_usage(self) -> float:
        """当前上下文使用率"""
        if not self.conversation_history:
            return 0.0
        # 粗略估算: 4字符≈1token
        total_chars = sum(len(str(m.get("content", ""))) for m in self.conversation_history)
        estimated_tokens = total_chars // 4
        return estimated_tokens / self.config.context_window

    def add_message(self, role: str, content: Any):
        """添加消息到历史"""
        self.conversation_history.append({"role": role, "content": content})

    def replace_history_with_summary(self, summary: list[dict]):
        """压缩: 替换对话历史为摘要"""
        self.conversation_history = summary

    def get_system_prompt(self) -> str:
        """构建系统提示 - 多源组装

        1. SKILLFORGE.md项目上下文
        2. 技能元数据(始终可见)
        3. 权限模式信息
        """
        parts = []
        # SKILLFORGE.md
        af_md = Path(self.cwd) / "SKILLFORGE.md"
        if af_md.exists():
            parts.append(af_md.read_text(encoding="utf-8"))
        # 技能listing
        if self.loaded_skills:
            skill_list = "\n".join(
                f"- {name}: {meta.get('description', '')[:100]}"
                for name, meta in self.loaded_skills.items()
            )
            parts.append(f"Available skills:\n{skill_list}")
        # 权限模式
        parts.append(f"Permission mode: {self.config.permission_mode}")
        return "\n\n".join(parts)

    def set_state(self, key: str, value: Any):
        """设置会话状态"""
        self.state[key] = value

    def get_state(self, key: str, default=None):
        """获取会话状态"""
        return self.state.get(key, default)
