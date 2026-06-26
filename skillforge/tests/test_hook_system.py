"""test_hook_system.py - Hook系统测试"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from src.core.hook_system import HookSystem
from src.models.hook_schema import (
    HookConfig, HookInput, HookEvent, HookType, PermissionDecision,
)


class TestHookSystem:
    def test_register_hook(self):
        hs = HookSystem()
        hook = HookConfig(type=HookType.COMMAND, command="echo ok")
        hs.register(HookEvent.PRE_TOOL_USE.value, hook)
        assert len(hs.registry[HookEvent.PRE_TOOL_USE.value]) == 1

    def test_matcher_exact(self):
        hs = HookSystem()
        assert hs._match_tool_name("Edit", "Edit") is True
        assert hs._match_tool_name("Edit", "Write") is False

    def test_matcher_pipe_or(self):
        hs = HookSystem()
        assert hs._match_tool_name("Edit|Write", "Edit") is True
        assert hs._match_tool_name("Edit|Write", "Write") is True
        assert hs._match_tool_name("Edit|Write", "Bash") is False

    def test_matcher_wildcard(self):
        hs = HookSystem()
        assert hs._match_tool_name("*", "Bash") is True

    def test_matcher_glob(self):
        hs = HookSystem()
        assert hs._match_tool_name("mcp__server__*", "mcp__server__tool1") is True

    def test_fire_no_hooks(self):
        hs = HookSystem()
        hook_input = HookInput(session_id="s1", cwd=".", tool_name="Bash")
        result = hs.fire(HookEvent.PRE_TOOL_USE.value, hook_input)
        assert result.permission_decision == PermissionDecision.ALLOW

    def test_stop_hook_recursion_guard(self):
        hs = HookSystem()
        hook_input = HookInput(
            session_id="s1", cwd=".",
            stop_hook_active=True,  # 防止递归
        )
        result = hs.fire(HookEvent.STOP.value, hook_input)
        # 应该立即返回不触发
        assert result.stop_decision is None

    def test_register_from_dict(self):
        hs = HookSystem()
        config = {
            "hooks": {
                "PreToolUse": [
                    {
                        "matcher": "Edit|Write",
                        "hooks": [
                            {"type": "command", "command": "echo test"}
                        ]
                    }
                ]
            }
        }
        hs.register_from_dict(config)
        assert len(hs.registry["PreToolUse"]) == 1
