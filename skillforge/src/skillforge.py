"""skillforge.py - 顶层API门面

一行代码创建可运行的SkillForge会话。
"""
from __future__ import annotations
from pathlib import Path
from typing import Optional

from .core.hook_system import HookSystem
from .core.permission import PermissionSystem
from .core.compaction import CompactionEngine
from .core.agent_loop import AgentLoop
from .core.skill_loader import SkillLoader
from .core.plugin_system import PluginSystem
from .core.fallback_chain import FallbackChain, ModelConfig
from .sdk.session import Session, SessionConfig
from .sdk.tool_registry import ToolRegistry
from .sdk.model_adapter import ModelAdapter


class SkillForge:
    """SkillForge - 企业通用化AI编程能力框架

    使用方式:
        forge = SkillForge.create(
            working_directory=".",
            settings_path="config/settings-strict.json",
        )
        result = forge.run("帮我修复登录bug")
    """

    def __init__(
        self,
        config: SessionConfig,
        settings: Optional[dict] = None,
        plugin_dirs: Optional[list[Path]] = None,
        skill_dirs: Optional[list[Path]] = None,
    ):
        self.config = config
        self.settings = settings or {}

        # 初始化核心组件
        self.hooks = HookSystem()
        self.permission = (
            PermissionSystem.from_settings(self.settings)
            if self.settings else PermissionSystem()
        )
        self.compaction = CompactionEngine(
            threshold=config.compaction_threshold,
            fallback_chain=None,
        )
        self.tool_registry = ToolRegistry()

        # 模型适配器
        model_config = ModelConfig(name=config.model, provider=config.provider)
        fallback_configs = [
            ModelConfig(name=m, provider=config.provider)
            for m in config.fallback_models
        ]
        self.fallback_chain = FallbackChain(
            primary=model_config, fallbacks=fallback_configs,
        )
        self.model_adapter = ModelAdapter(self.fallback_chain)

        # 插件系统
        self.plugin_system = PluginSystem(plugin_dirs or [])
        self._load_plugins()

        # 技能加载器
        self.skill_loader = SkillLoader(
            skill_dirs or [], context_window=config.context_window,
        )

        # Agent Loop
        self.agent_loop = AgentLoop(
            hooks=self.hooks,
            permission=self.permission,
            compaction=self.compaction,
            model_adapter=self.model_adapter,
            tool_registry=self.tool_registry,
            max_stop_hook_blocks=8,
        )

        self._register_hooks_from_plugins()

    @classmethod
    def create(
        cls,
        working_directory: str = ".",
        settings_path: Optional[str] = None,
        model: str = "sonnet",
        provider: str = "anthropic",
        context_window: int = 200_000,
        fallback_models: Optional[list[str]] = None,
    ) -> "SkillForge":
        """便捷创建方法"""
        import json
        settings = {}
        if settings_path and Path(settings_path).exists():
            settings = json.loads(Path(settings_path).read_text(encoding="utf-8"))

        config = SessionConfig(
            working_directory=working_directory,
            context_window=context_window,
            model=model,
            provider=provider,
            fallback_models=fallback_models or [],
        )

        # 发现插件和技能目录
        cwd = Path(working_directory)
        plugin_dirs = [cwd / "plugins"]
        skill_dirs = [cwd / "skills"]

        return cls(
            config=config, settings=settings,
            plugin_dirs=plugin_dirs, skill_dirs=skill_dirs,
        )

    def run(self, prompt: str, session: Optional[Session] = None) -> dict:
        """运行Agent Loop"""
        if session is None:
            session = Session(self.config)
        # 预加载技能元数据
        skills = self.skill_loader.load_metadata()
        session.loaded_skills = {s.name: {"description": s.description} for s in skills}

        result = self.agent_loop.run(prompt, session)
        return {
            "output": result.output,
            "tool_calls_made": result.tool_calls_made,
            "stop_hook_fired": result.stop_hook_fired,
            "compacted": result.compacted,
            "error": result.error,
        }

    def run_with_agent(self, agent_name: str, prompt: str) -> dict:
        """用指定Agent运行"""
        agents = self.plugin_system.get_all_agents()
        agent = next((a for a in agents if a.name == agent_name), None)
        if not agent:
            return {"error": f"Agent '{agent_name}' not found"}

        # 用Agent的system_prompt和tools配置
        session = Session(self.config)
        session.set_state("active_agent", agent.name)
        return self.run(prompt, session)

    def _load_plugins(self):
        """加载所有插件"""
        self.plugin_system.discover_all()

    def _register_hooks_from_plugins(self):
        """从插件注册Hook"""
        for plugin_name, hooks_config in self.plugin_system.get_all_hooks():
            try:
                self.hooks.register_from_dict(hooks_config)
            except Exception:
                continue  # 单个插件Hook失败不影响整体

    def reload_skills(self):
        """热重载技能 - 增量更新"""
        delta = self.skill_loader.hot_reload()
        return {
            "added": [s.name for s in delta.added],
            "modified": [s.name for s in delta.modified],
            "removed": delta.removed,
        }

    def status(self) -> dict:
        """获取当前状态"""
        # 合并插件技能 + 独立技能目录的技能
        plugin_skills = self.plugin_system.get_all_skills()
        standalone_skills = self.skill_loader.load_metadata()
        all_skill_names = list({s.name for s in plugin_skills + standalone_skills})
        return {
            "plugins": list(self.plugin_system.plugins.keys()),
            "agents": [a.name for a in self.plugin_system.get_all_agents()],
            "skills": all_skill_names,
            "tools": list(self.tool_registry.tools.keys()),
            "permission_mode": self.permission.mode.value,
            "model": self.config.model,
        }
