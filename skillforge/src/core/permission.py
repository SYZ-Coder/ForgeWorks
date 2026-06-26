"""permission.py - 6层权限防御体系

Permission-as-Architecture: 权限是架构骨架而非覆盖层。
默认限制、显式放行 - 逆向安全思维。
"""
from __future__ import annotations
from typing import Optional

from ..models.permission_schema import (
    PermissionMode, PermissionRules, RuleAction, EnterpriseConfig,
    SandboxConfig, PermissionDecision,
)
from ..models.tool_schema import ToolCall


class PermissionSystem:
    """6层权限防御体系

    Layer 1: Permission Modes (default/auto/acceptEdits/plan/bypass)
    Layer 2: Permission Rules (Tool级粒度, Tool(param:value)参数匹配)
    Layer 3: Enterprise Managed Settings (不可覆盖)
    Layer 4: Sandbox (Bash工具隔离, 网络限制)
    Layer 5: Hook Permission Gates (可编程)
    Layer 6: Settings Hierarchy (Enterprise > User > Project > Local)
    """

    def __init__(
        self,
        mode: PermissionMode = PermissionMode.DEFAULT,
        rules: Optional[PermissionRules] = None,
        enterprise: Optional[EnterpriseConfig] = None,
        sandbox: Optional[SandboxConfig] = None,
    ):
        self.mode = mode
        self.rules = rules or PermissionRules()
        self.enterprise = enterprise or EnterpriseConfig()
        self.sandbox = sandbox or SandboxConfig()

    @classmethod
    def from_settings(cls, settings: dict) -> "PermissionSystem":
        """从settings.json创建权限系统"""
        perms = settings.get("permissions", {})
        mode = PermissionMode(perms.get("mode", "default"))
        rules = PermissionRules.from_dict(perms)

        enterprise = EnterpriseConfig(
            disable_bypass_mode=perms.get("disableBypassPermissionsMode") == "disable",
            allow_managed_permission_rules_only=settings.get("allowManagedPermissionRulesOnly", False),
            allow_managed_hooks_only=settings.get("allowManagedHooksOnly", False),
            strict_known_marketplaces=settings.get("strictKnownMarketplaces", []),
            enforce_available_models=settings.get("enforceAvailableModels", []),
        )

        sandbox_data = settings.get("sandbox", {})
        network_data = sandbox_data.get("network", {})
        from ..models.permission_schema import NetworkConfig
        sandbox = SandboxConfig(
            enabled=sandbox_data.get("enabled", False),
            auto_allow_if_sandboxed=sandbox_data.get("autoAllowBashIfSandboxed", False),
            allow_unsandboxed=sandbox_data.get("allowUnsandboxedCommands", True),
            excluded_commands=sandbox_data.get("excludedCommands", []),
            network=NetworkConfig(
                allow_local_binding=network_data.get("allowLocalBinding", False),
                allow_all_unix_sockets=network_data.get("allowAllUnixSockets", False),
                allowed_domains=network_data.get("allowedDomains", []),
                denied_domains=network_data.get("deniedDomains", []),
                http_proxy_port=network_data.get("httpProxyPort"),
                socks_proxy_port=network_data.get("socksProxyPort"),
            ),
        )
        return cls(mode=mode, rules=rules, enterprise=enterprise, sandbox=sandbox)

    def evaluate(self, tool_call: ToolCall, hook_decision: Optional[RuleAction] = None) -> PermissionDecision:
        """依次评估6层权限 - deny优先级最高"""

        # Layer 3: Enterprise Managed Settings (不可被低层放宽) - 最先检查deny
        enterprise_action = self._evaluate_enterprise(tool_call)
        if enterprise_action == RuleAction.DENY:
            return PermissionDecision(RuleAction.DENY, "Blocked by enterprise policy", "enterprise")

        # Layer 2: Permission Rules评估 (Tool级粒度) - 精确规则优先
        rule_action = self.rules.evaluate(tool_call.name, tool_call.input)
        # 如果规则精确匹配(deny/allow), 以规则为准
        if rule_action == RuleAction.DENY:
            return PermissionDecision(RuleAction.DENY, "Blocked by permission rule", "rules")
        if rule_action == RuleAction.ALLOW:
            # allow规则生效, 但仍需检查sandbox和Bypass禁用
            return self._check_post_rule(tool_call, "rules:allow")

        # Layer 1: Permission Mode评估 (作为无规则匹配时的默认行为)
        mode_action = self._evaluate_mode(tool_call)
        if mode_action == RuleAction.DENY:
            return PermissionDecision(RuleAction.DENY, "Blocked by permission mode", "mode")

        # Layer 4: Sandbox评估 (Bash工具)
        if tool_call.name == "Bash":
            sandbox_action = self._evaluate_sandbox(tool_call)
            if sandbox_action == RuleAction.DENY:
                return PermissionDecision(RuleAction.DENY, "Blocked by sandbox", "sandbox")
            # 沙箱=ASK, 与mode合并
            if sandbox_action == RuleAction.ASK and mode_action != RuleAction.DENY:
                mode_action = RuleAction.ASK

        # Layer 5: Hook Permission Gates (可编程)
        if hook_decision:
            if hook_decision == RuleAction.DENY:
                return PermissionDecision(RuleAction.DENY, "Blocked by hook gate", "hook")
            if hook_decision == RuleAction.ALLOW and enterprise_action != RuleAction.DENY:
                return PermissionDecision(RuleAction.ALLOW, "Allowed by hook gate", "hook")

        # 默认: 使用mode决策 (DEFAULT->ASK, BYPASS->ALLOW, ACCEPT_EDITS->ALLOW for edits)
        return PermissionDecision(mode_action, layer="mode-default")

    def _check_post_rule(self, tool_call: ToolCall, layer: str) -> PermissionDecision:
        """规则ALLOW后的后续检查(sandbox等)"""
        if tool_call.name == "Bash":
            sandbox_action = self._evaluate_sandbox(tool_call)
            if sandbox_action == RuleAction.DENY:
                return PermissionDecision(RuleAction.DENY, "Blocked by sandbox", "sandbox")
        return PermissionDecision(RuleAction.ALLOW, f"Allowed by {layer}", layer)

    def _evaluate_mode(self, tool_call: ToolCall) -> RuleAction:
        """Layer 1: Mode评估"""
        if self.mode == PermissionMode.BYPASS:
            # bypass可被企业层禁用
            return RuleAction.ALLOW if not self.enterprise.disable_bypass_mode else RuleAction.ASK
        if self.mode == PermissionMode.ACCEPT_EDITS:
            if tool_call.name in ("Edit", "Write", "NotebookEdit"):
                return RuleAction.ALLOW
            return RuleAction.ASK
        if self.mode == PermissionMode.PLAN:
            # plan模式需先审批规划
            return RuleAction.ASK
        if self.mode == PermissionMode.AUTO:
            # auto模式由classifier决策 (这里简化为allow)
            return RuleAction.ALLOW
        # default模式
        return RuleAction.ASK

    def _evaluate_enterprise(self, tool_call: ToolCall) -> RuleAction:
        """Layer 3: 企业设置 - 锁定低层不可放宽"""
        # 危险路径阻止
        if tool_call.name == "Bash":
            cmd = tool_call.input.get("command", "")
            if self._is_dangerous_command(cmd):
                return RuleAction.DENY
        return RuleAction.ALLOW

    def _is_dangerous_command(self, cmd: str) -> bool:
        """检测危险命令"""
        dangerous_patterns = [
            r"rm\s+-rf\s+/(?:\s|$)",
            r"rm\s+-rf\s+\$HOME",
            r"rm\s+-rf\s+~",
            r"rm\s+-rf\s+C:\\Windows",
            r":\(\)\{.*\};:\(",  # fork bomb
            r"mkfs\.",
            r"dd\s+if=.*of=/dev/[sh]d",
        ]
        for pattern in dangerous_patterns:
            if any(p in cmd for p in ["rm -rf /", "rm -rf $HOME", "rm -rf ~"]):
                return True
            import re
            if re.search(pattern, cmd):
                return True
        return False

    def _evaluate_sandbox(self, tool_call: ToolCall) -> RuleAction:
        """Layer 4: Sandbox评估 (仅Bash)"""
        if not self.sandbox.enabled:
            if not self.sandbox.allow_unsandboxed:
                return RuleAction.DENY  # 强制沙箱
            return RuleAction.ALLOW

        # 沙箱内检查网络访问
        cmd = tool_call.input.get("command", "")
        if self._has_network_access(cmd):
            if not self.sandbox.network.allowed_domains:
                return RuleAction.DENY  # 无允许域名=无网络

        # 沙箱≠信任: autoAllowBashIfSandboxed默认False
        if self.sandbox.auto_allow_if_sandboxed:
            return RuleAction.ALLOW
        return RuleAction.ASK

    def _has_network_access(self, cmd: str) -> bool:
        """检测命令是否需要网络访问"""
        network_indicators = ["curl", "wget", "git clone", "git push", "git pull",
                             "npm install", "pip install", "ssh", "scp"]
        return any(ind in cmd for ind in network_indicators)

    def _resolve_action(self, *actions: RuleAction) -> RuleAction:
        """决策优先级: deny > ask > allow"""
        if RuleAction.DENY in actions:
            return RuleAction.DENY
        if RuleAction.ASK in actions:
            return RuleAction.ASK
        return RuleAction.ALLOW
