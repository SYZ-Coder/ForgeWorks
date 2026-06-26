"""agent_definition.py - Markdown Agent定义解析器

Agent定义为.md文件+YAML frontmatter。
description字段作为触发引擎, <example>块做few-shot分类。
"""
from __future__ import annotations
import re
from pathlib import Path
from typing import Optional

from ..models.agent_schema import AgentDefinition, AgentExample


class AgentDefinitionParser:
    """Markdown Agent定义解析器"""

    def parse(self, md_file: Path) -> Optional[AgentDefinition]:
        """解析Agent .md文件 - frontmatter + body"""
        if not md_file.exists():
            return None
        content = md_file.read_text(encoding="utf-8")

        frontmatter, body = self._split_frontmatter(content)
        examples = self._parse_examples(body)

        tools = self._parse_list(frontmatter.get("tools"))
        disallowed = self._parse_list(frontmatter.get("disallowed-tools"))

        return AgentDefinition(
            name=frontmatter.get("name", md_file.stem),
            description=frontmatter.get("description", ""),
            system_prompt=body,
            model=frontmatter.get("model", "inherit"),
            color=frontmatter.get("color", "blue"),
            tools=tools,
            disallowed_tools=disallowed,
            isolation=frontmatter.get("isolation"),
            initial_prompt=frontmatter.get("initialPrompt"),
            examples=examples,
            path=str(md_file),
        )

    def auto_route(self, user_prompt: str, agents: list[AgentDefinition]) -> Optional[AgentDefinition]:
        """自动路由 - 用description+example做few-shot分类

        无需单独分类器! 用LLM自身语言理解匹配。
        """
        if not agents:
            return None
        best_agent = None
        best_score = 0.0
        for agent in agents:
            score = agent.should_trigger(user_prompt)
            if score > best_score:
                best_score = score
                best_agent = agent
        # 阈值: 至少0.2的置信度才触发
        return best_agent if best_score >= 0.2 else None

    def _split_frontmatter(self, content: str) -> tuple[dict, str]:
        """分离YAML frontmatter和Markdown body"""
        match = re.match(r"^---\s*\n(.*?)\n---\s*\n?(.*)", content, re.DOTALL)
        if not match:
            return {}, content
        yaml_text, body = match.groups()
        return self._parse_simple_yaml(yaml_text), body

    def _parse_examples(self, body: str) -> list[AgentExample]:
        """解析<example>块 - few-shot触发分类"""
        examples = []
        # 匹配 <example> ... </example>
        pattern = r"<example>\s*(.*?)\s*</example>"
        for match in re.finditer(pattern, body, re.DOTALL):
            example_text = match.group(1)
            examples.append(self._parse_single_example(example_text))
        return examples

    def _parse_single_example(self, text: str) -> AgentExample:
        """解析单个<example>块"""
        example = AgentExample()
        # Context: ...
        context_match = re.search(r"Context:\s*(.*?)(?=\n(?:user|assistant):|\Z)", text, re.DOTALL)
        if context_match:
            example.context = context_match.group(1).strip()
        # user: "..."
        user_match = re.search(r'user:\s*"?(.*?)"?(?=\nassistant:|\Z)', text, re.DOTALL)
        if user_match:
            example.user_message = user_match.group(1).strip().strip('"')
        # <commentary>...</commentary>
        commentary_match = re.search(r"<commentary>\s*(.*?)\s*</commentary>", text, re.DOTALL)
        if commentary_match:
            example.commentary = commentary_match.group(1).strip()
        # 第二个assistant (触发响应)
        assistant_matches = re.findall(r"assistant:\s*(.*?)(?=\n(?:user|assistant|<|\Z))", text, re.DOTALL)
        if assistant_matches:
            example.assistant_response = assistant_matches[0].strip()
            if len(assistant_matches) > 1:
                example.trigger_response = assistant_matches[1].strip()
        return example

    def _parse_simple_yaml(self, yaml_text: str) -> dict:
        """简单YAML解析"""
        result = {}
        current_list_key = None
        for line in yaml_text.split("\n"):
            stripped = line.strip()
            if not stripped or stripped.startswith("#"):
                continue
            if line.startswith("  - ") and current_list_key:
                val = stripped[2:].strip().strip('"')
                if isinstance(result[current_list_key], list):
                    result[current_list_key].append(val)
                continue
            if ":" in stripped:
                key, _, value = stripped.partition(":")
                key = key.strip()
                value = value.strip().strip('"')
                if not value:
                    result[key] = []
                    current_list_key = key
                else:
                    result[key] = value
                    current_list_key = None
        return result

    def _parse_list(self, value) -> list[str]:
        if isinstance(value, list):
            return value
        if isinstance(value, str):
            return [s.strip() for s in value.split(",")]
        return []
