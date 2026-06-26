"""skill_schema.py - 渐进式技能加载的三级模型

虚拟内存式设计: 元数据始终可见(低开销) → 核心按需加载 → 参考惰性读取。
"""
from __future__ import annotations
from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional


@dataclass
class SkillMetadata:
    """Tier 1: 元数据 (~100字/技能, 始终可见)

    description = 触发引擎: 第三人称+引号触发短语
    "This skill should be used when the user asks to..."
    """
    name: str
    description: str
    version: str = "0.1.0"
    path: Optional[Path] = None          # skill目录路径
    allowed_tools: list[str] = field(default_factory=list)
    disallowed_tools: list[str] = field(default_factory=list)
    model: Optional[str] = None
    context: Optional[str] = None         # "fork"在子Agent上下文运行

    def to_listing(self) -> str:
        """生成always-in-context的listing文本"""
        return f"- {self.name}: {self.description}"


@dataclass
class SkillBody:
    """Tier 2: SKILL.md体 (<5k字, 激活时加载)

    包含核心概念+流程+快速参考+资源指针。
    """
    frontmatter: dict
    body: str                            # Markdown体
    references: list[str] = field(default_factory=list)  # 可加载引用列表
    examples: list[str] = field(default_factory=list)
    scripts: list[str] = field(default_factory=list)


@dataclass
class SkillReference:
    """Tier 3: 引用文件 (按需Read加载到上下文)"""
    path: str
    description: str
    content: Optional[str] = None        # 懒加载内容


@dataclass
class SkillDelta:
    """热重载增量 - 只通告变更的技能"""
    added: list[SkillMetadata] = field(default_factory=list)
    modified: list[SkillMetadata] = field(default_factory=list)
    removed: list[str] = field(default_factory=list)


@dataclass
class SkillBudget:
    """技能描述Token预算管理

    演进: 250字符 -> 1536字符 -> 2%上下文窗口(当前)
    百分比比固定值更好: 小上下文不被淹没, 大上下文能展示更多。
    """
    context_window: int = 200_000        # 默认200K
    budget_pct: float = 0.02             # 2% of context

    @property
    def char_budget(self) -> int:
        """字符预算"""
        return int(self.context_window * self.budget_pct)

    def truncate_listing(self, skills: list[SkillMetadata]) -> tuple[list[SkillMetadata], int]:
        """截断技能listing到预算内 - 返回(保留列表, 被截断数)"""
        kept = []
        total = 0
        for skill in skills:
            listing = skill.to_listing()
            if total + len(listing) > self.char_budget:
                # 剩余的被截断
                truncated = len(skills) - len(kept)
                return kept, truncated
            kept.append(skill)
            total += len(listing)
        return kept, 0
