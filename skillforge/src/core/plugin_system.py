"""plugin_system.py - Convention-over-Configuration插件系统

文件位置即注册, .md文件=命令定义, 目录结构=组件发现。
零构建步骤、零注册API、零生命周期Hook - 放入文件即工作。
"""
from __future__ import annotations
from pathlib import Path
from typing import Optional

from .skill_loader import SkillLoader
from .agent_definition import AgentDefinitionParser
from ..models.skill_schema import SkillMetadata
from ..models.agent_schema import AgentDefinition
from ..models.hook_schema import HookConfig  # noqa: F401

from dataclasses import dataclass, field


@dataclass
class PluginManifest:
    """插件manifest - 最小只需name字段"""
    name: str
    description: str = ""
    version: str = "0.1.0"
    author: str = ""
    source: Optional[str] = None  # 相对路径


@dataclass
class Plugin:
    """完整插件 - 自动发现的组件"""
    manifest: PluginManifest
    path: Path
    commands: list[Path] = field(default_factory=list)        # commands/*.md
    agents: list[AgentDefinition] = field(default_factory=list)  # agents/*.md
    skills: list[SkillMetadata] = field(default_factory=list)   # skills/*/SKILL.md
    hooks_config: Optional[dict] = None                        # hooks/hooks.json
    mcp_config: Optional[dict] = None                          # .mcp.json


class PluginSystem:
    """Convention-over-Config插件系统"""

    def __init__(self, plugin_dirs: list[Path]):
        self.plugin_dirs = [Path(d) for d in plugin_dirs]
        self.plugins: dict[str, Plugin] = {}
        self.agent_parser = AgentDefinitionParser()

    def discover_all(self) -> list[Plugin]:
        """发现所有插件 - 扫描.claude-plugin/plugin.json标记"""
        discovered = []
        for plugin_dir in self.plugin_dirs:
            if not plugin_dir.exists():
                continue
            for entry in sorted(plugin_dir.iterdir()):
                if not entry.is_dir():
                    continue
                manifest_path = entry / ".claude-plugin" / "plugin.json"
                if not manifest_path.exists():
                    continue
                plugin = self._load_plugin(entry)
                if plugin:
                    self.plugins[plugin.manifest.name] = plugin
                    discovered.append(plugin)
        return discovered

    def _load_plugin(self, plugin_path: Path) -> Optional[Plugin]:
        """加载单个插件 - 按约定扫描组件目录"""
        manifest = self._load_manifest(plugin_path)
        if not manifest:
            return None

        # 自动发现commands/
        commands = self._list_md_files(plugin_path / "commands")

        # 自动发现agents/
        agents = []
        agents_dir = plugin_path / "agents"
        if agents_dir.exists():
            for md_file in sorted(agents_dir.glob("*.md")):
                agent = self.agent_parser.parse(md_file)
                if agent:
                    agents.append(agent)

        # 自动发现skills/
        skills = []
        skills_dir = plugin_path / "skills"
        if skills_dir.exists():
            loader = SkillLoader([skills_dir])
            skills = loader.load_metadata()

        # 自动发现hooks/hooks.json
        hooks_config = None
        hooks_path = plugin_path / "hooks" / "hooks.json"
        if hooks_path.exists():
            import json
            hooks_config = json.loads(hooks_path.read_text(encoding="utf-8"))

        # 自动发现.mcp.json
        mcp_config = None
        mcp_path = plugin_path / ".mcp.json"
        if mcp_path.exists():
            import json
            mcp_config = json.loads(mcp_path.read_text(encoding="utf-8"))

        return Plugin(
            manifest=manifest,
            path=plugin_path,
            commands=commands,
            agents=agents,
            skills=skills,
            hooks_config=hooks_config,
            mcp_config=mcp_config,
        )

    def _load_manifest(self, plugin_path: Path) -> Optional[PluginManifest]:
        """加载plugin.json - 最小只需name"""
        manifest_path = plugin_path / ".claude-plugin" / "plugin.json"
        if not manifest_path.exists():
            return None
        import json
        data = json.loads(manifest_path.read_text(encoding="utf-8"))
        return PluginManifest(
            name=data.get("name", plugin_path.name),
            description=data.get("description", ""),
            version=data.get("version", "0.1.0"),
            author=data.get("author", {}).get("name", "") if isinstance(data.get("author"), dict) else str(data.get("author", "")),
            source=str(plugin_path),
        )

    def _list_md_files(self, directory: Path) -> list[Path]:
        """列出目录中所有.md文件"""
        if not directory.exists():
            return []
        return sorted(directory.glob("*.md"))

    def get_all_agents(self) -> list[AgentDefinition]:
        """获取所有插件的Agent"""
        agents = []
        for plugin in self.plugins.values():
            agents.extend(plugin.agents)
        return agents

    def get_all_skills(self) -> list[SkillMetadata]:
        """获取所有插件的Skill"""
        skills = []
        for plugin in self.plugins.values():
            skills.extend(plugin.skills)
        return skills

    def get_all_hooks(self) -> list[tuple[str, dict]]:
        """获取所有插件的Hook配置 (event_name, config)"""
        hooks = []
        for plugin in self.plugins.values():
            if plugin.hooks_config:
                hooks.append((plugin.manifest.name, plugin.hooks_config))
        return hooks

    def find_command(self, name: str) -> Optional[Path]:
        """查找命令文件"""
        for plugin in self.plugins.values():
            for cmd in plugin.commands:
                if cmd.stem == name:
                    return cmd
        return None
