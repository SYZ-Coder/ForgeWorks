"""test_permission.py - 权限系统测试"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from src.core.permission import PermissionSystem
from src.models.permission_schema import (
    PermissionMode, PermissionRules, ToolParamRule, RuleAction,
)
from src.models.tool_schema import ToolCall


class TestPermissionSystem:
    def test_default_mode_asks(self):
        ps = PermissionSystem(mode=PermissionMode.DEFAULT)
        tc = ToolCall(id="1", name="Bash", input={"command": "ls"})
        decision = ps.evaluate(tc)
        assert decision.action == RuleAction.ASK

    def test_bypass_mode_allows(self):
        ps = PermissionSystem(mode=PermissionMode.BYPASS)
        tc = ToolCall(id="1", name="Bash", input={"command": "ls"})
        decision = ps.evaluate(tc)
        assert decision.action == RuleAction.ALLOW

    def test_dangerous_command_blocked(self):
        ps = PermissionSystem(mode=PermissionMode.BYPASS)
        tc = ToolCall(id="1", name="Bash", input={"command": "rm -rf /"})
        decision = ps.evaluate(tc)
        assert decision.action == RuleAction.DENY

    def test_allow_rule(self):
        rules = PermissionRules(allow=[ToolParamRule.parse("Bash(git log:*)")])
        ps = PermissionSystem(mode=PermissionMode.DEFAULT, rules=rules)
        tc = ToolCall(id="1", name="Bash", input={"command": "git log --oneline"})
        decision = ps.evaluate(tc)
        assert decision.action == RuleAction.ALLOW

    def test_deny_rule_overrides_allow(self):
        rules = PermissionRules(
            allow=[ToolParamRule.parse("Bash(git:*)")],
            deny=[ToolParamRule.parse("Bash(git push:*)")],
        )
        ps = PermissionSystem(mode=PermissionMode.DEFAULT, rules=rules)
        tc = ToolCall(id="1", name="Bash", input={"command": "git push origin"})
        decision = ps.evaluate(tc)
        assert decision.action == RuleAction.DENY

    def test_tool_param_rule_parse(self):
        rule = ToolParamRule.parse("Bash(git commit:*)")
        assert rule.tool_name == "Bash"
        assert rule.param == "command"
        # 解析器规范化 Bash(git commit:*) -> value_pattern='git commit*' (见 parse() 文档)
        assert rule.value_pattern == "git commit*"

    def test_tool_param_rule_matches(self):
        rule = ToolParamRule.parse("Bash(git commit:*)")
        assert rule.matches("Bash", {"command": "git commit -m fix"}) is True
        assert rule.matches("Bash", {"command": "ls"}) is False

    def test_agent_model_rule(self):
        rule = ToolParamRule.parse("Agent(model:opus)")
        assert rule.matches("Agent", {"model": "opus"}) is True
        assert rule.matches("Agent", {"model": "sonnet"}) is False

    def test_from_settings(self):
        settings = {
            "permissions": {
                "mode": "default",
                "deny": ["WebSearch"],
                "allow": ["Read", "Grep"],
            },
            "allowManagedPermissionRulesOnly": True,
        }
        ps = PermissionSystem.from_settings(settings)
        assert ps.mode == PermissionMode.DEFAULT
        assert ps.enterprise.allow_managed_permission_rules_only is True
