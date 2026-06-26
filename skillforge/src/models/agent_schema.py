"""agent_schema.py - Markdown Agent定义模型

Agent定义为Markdown文件+YAML frontmatter。
description字段作为触发引擎, <example>块做few-shot分类。
"""
from __future__ import annotations
from dataclasses import dataclass, field
from enum import Enum
from typing import Optional


class AgentColor(str, Enum):
    """颜色系统 = 视觉命名空间"""
    BLUE = "blue"          # 分析/审查
    CYAN = "cyan"          # 文档/信息
    GREEN = "green"        # 创建/生成
    YELLOW = "yellow"      # 警告/验证
    RED = "red"            # 安全/严重
    MAGENTA = "magenta"   # 变换/创意
    PINK = "pink"          # 专门分析


@dataclass
class AgentExample:
    """<example>块 - few-shot触发分类

    结构:
        Context: [情境]
        user: "[用户消息]"
        assistant: "[Claude响应]"
        <commentary>[为什么触发此Agent]</commentary>
        assistant: "[触发Agent]"
    """
    context: str = ""
    user_message: str = ""
    assistant_response: str = ""
    commentary: str = ""
    trigger_response: str = ""


@dataclass
class AgentDefinition:
    """Agent完整定义 - Markdown文件+YAML frontmatter"""
    name: str                            # 3-50字符, kebab-case
    description: str                     # 触发引擎
    system_prompt: str                   # Markdown体 = Agent的系统提示
    model: str = "inherit"               # inherit|sonnet|opus|haiku
    color: str = "blue"
    tools: list[str] = field(default_factory=list)         # 最小权限原则
    disallowed_tools: list[str] = field(default_factory=list)
    isolation: Optional[str] = None      # "worktree"声明式隔离
    initial_prompt: Optional[str] = None
    examples: list[AgentExample] = field(default_factory=list)
    path: Optional[str] = None           # .md文件路径

    @property
    def is_analysis(self) -> bool:
        """分析模式Agent (blue/cyan/yellow)"""
        return self.color in ("blue", "cyan", "yellow")

    @property
    def is_generation(self) -> bool:
        """生成模式Agent (green)"""
        return self.color == "green"

    @property
    def is_validation(self) -> bool:
        """验证模式Agent (yellow/red)"""
        return self.color in ("yellow", "red")

    @property
    def is_orchestration(self) -> bool:
        """编排模式Agent (magenta)"""
        return self.color == "magenta"

    def should_trigger(self, user_prompt: str) -> float:
        """判断用户prompt是否应触发此Agent

        无需单独分类器! 用语义匹配description+examples。
        返回0-1的置信度。
        """
        # 简化版: 基于关键词匹配
        # 生产环境应使用LLM做语义匹配
        prompt_lower = user_prompt.lower()
        score = 0.0

        # description关键词匹配
        desc_words = [w.strip('"').lower() for w in self.description.split()
                      if len(w) > 3 and w not in ("this", "that", "when", "user", "asks")]
        matches = sum(1 for word in desc_words if word in prompt_lower)
        if desc_words:
            score += (matches / len(desc_words)) * 0.6

        # example用户消息匹配
        for example in self.examples:
            example_words = set(example.user_message.lower().split())
            prompt_words = set(prompt_lower.split())
            overlap = len(example_words & prompt_words)
            if example_words:
                score += (overlap / len(example_words)) * 0.4

        return min(score, 1.0)


@dataclass
class AgentOpts:
    """Workflow中生成子Agent的选项"""
    schema: Optional[dict] = None        # StructuredOutput强制结构化输出
    model: Optional[str] = None
    isolation: Optional[str] = None      # "worktree"
    phase: Optional[str] = None
    effort: Optional[str] = None
    label: Optional[str] = None
    agent_type: Optional[str] = None     # 指定Agent定义
