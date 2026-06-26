"""permission_schema.py - 6层权限防御体系的数据模型

Permission-as-Architecture: 权限是架构骨架而非覆盖层。
"""
from __future__ import annotations
from dataclasses import dataclass, field
from enum import Enum
from typing import Optional


class PermissionMode(str, Enum):
    """Layer 1: Permission Modes"""
    DEFAULT = "default"               # 每个影响性工具需用户确认
    AUTO = "auto"                     # Auto-Mode Classifier自动决策
    ACCEPT_EDITS = "acceptEdits"     # 自动接受编辑
    PLAN = "plan"                     # 先审批规划再执行
    BYPASS = "bypassPermissions"     # 全部自动通过(可被企业层禁用)


class RuleAction(str, Enum):
    """Layer 2: 规则动作"""
    ALLOW = "allow"
    ASK = "ask"
    DENY = "deny"


@dataclass
class ToolParamRule:
    """Tool(param:value) 参数级权限匹配规则

    语法: ToolName(paramName:valuePattern)
    通配符 * 在任意位置匹配任何内容。

    示例:
        Bash(git commit:*)    -> 只允许git commit命令
        Agent(model:opus)     -> 阻止Opus子Agent
        Read(~/.ssh/**)        -> 匹配敏感文件路径
        WebFetch(domain:*.example.com) -> 匹配子域名
    """
    tool_name: str                    # Bash, Read, Edit, Agent, mcp__server__*
    param: Optional[str] = None       # command, model, file_path, domain
    value_pattern: Optional[str] = None  # 带通配符的匹配模式

    @classmethod
    def parse(cls, rule_str: str) -> "ToolParamRule":
        """解析规则字符串: 'Bash(git commit:*)' -> ToolParamRule

        两种形式:
            Bash(git commit:*)  -> Bash命令匹配 'git commit' 前缀
                param='command', value_pattern='git commit*'
            Agent(model:opus)    -> Agent工具匹配model参数
                param='model', value_pattern='opus'
        """
        if "(" not in rule_str:
            return cls(tool_name=rule_str)
        tool_name, rest = rule_str.split("(", 1)
        rest = rest.rstrip(")")

        # 特殊参数: 已知param名 (model, domain, file_path等)
        known_params = ("model", "domain", "file_path", "path")
        if ":" in rest:
            param, value = rest.split(":", 1)
            if param in known_params:
                # Agent(model:opus), WebFetch(domain:*.example.com)
                return cls(tool_name=tool_name, param=param, value_pattern=value)
            # Bash(git commit:*) 形式 - param其实是command的值模式
            # 重写为: param='command', value_pattern='git commit*'
            return cls(tool_name=tool_name, param="command",
                       value_pattern=f"{param} {value}".rstrip(" *").rstrip() + "*"
                       if value == "*" else f"{param} {value}")
        # Bash(git push) 形式 - 无通配符
        return cls(tool_name=tool_name, param="command", value_pattern=rest)

    def matches(self, tool_name: str, tool_input: dict) -> bool:
        """检查工具调用是否匹配此规则"""
        if not self._match_tool_name(tool_name):
            return False
        if not self.param or not self.value_pattern:
            return True
        actual_value = tool_input.get(self.param, "")
        return self._match_value(actual_value, self.value_pattern)

    def _match_tool_name(self, tool_name: str) -> bool:
        """工具名匹配 - 支持glob"""
        pattern = self.tool_name
        if pattern == "*":
            return True
        if pattern.endswith("__*"):
            # mcp__server__* 匹配该server所有工具
            prefix = pattern[:-2]
            return tool_name.startswith(prefix)
        return pattern == tool_name

    def _match_value(self, actual: str, pattern: str) -> bool:
        """值匹配 - 支持前缀匹配和通配符

        对于Bash命令: pattern='git commit*' 匹配 'git commit -m fix'
        对于参数值: pattern='opus' 匹配 'opus', pattern='*.example.com' 匹配子域名
        """
        actual_str = str(actual)
        # 精确匹配
        if pattern == actual_str:
            return True
        # 通配符匹配
        if "*" in pattern:
            import fnmatch
            return fnmatch.fnmatch(actual_str, pattern)
        # 前缀匹配: pattern是actual的开头 (Bash命令场景)
        # 'git commit*' 已被通配符处理, 这里处理 'git push' 匹配 'git push origin'
        if actual_str.startswith(pattern):
            return True
        return False


@dataclass
class PermissionRules:
    """Layer 2: 权限规则集 - allow/ask/deny"""
    allow: list[ToolParamRule] = field(default_factory=list)
    ask: list[ToolParamRule] = field(default_factory=list)
    deny: list[ToolParamRule] = field(default_factory=list)

    @classmethod
    def from_dict(cls, data: dict) -> "PermissionRules":
        return cls(
            allow=[ToolParamRule.parse(r) for r in data.get("allow", [])],
            ask=[ToolParamRule.parse(r) for r in data.get("ask", [])],
            deny=[ToolParamRule.parse(r) for r in data.get("deny", [])],
        )

    def evaluate(self, tool_name: str, tool_input: dict) -> RuleAction:
        """评估工具调用 - deny > ask > allow > default"""
        # deny优先级最高
        for rule in self.deny:
            if rule.matches(tool_name, tool_input):
                return RuleAction.DENY
        for rule in self.ask:
            if rule.matches(tool_name, tool_input):
                return RuleAction.ASK
        for rule in self.allow:
            if rule.matches(tool_name, tool_input):
                return RuleAction.ALLOW
        return RuleAction.ASK  # 默认ask


@dataclass
class SandboxConfig:
    """Layer 4: Sandbox配置"""
    enabled: bool = False
    auto_allow_if_sandboxed: bool = False   # 即使沙箱也不自动信任!
    allow_unsandboxed: bool = True
    excluded_commands: list[str] = field(default_factory=list)
    network: "NetworkConfig" = field(default_factory=lambda: NetworkConfig())


@dataclass
class NetworkConfig:
    """沙箱网络限制"""
    allow_local_binding: bool = False
    allow_all_unix_sockets: bool = False
    allowed_domains: list[str] = field(default_factory=list)
    denied_domains: list[str] = field(default_factory=list)
    http_proxy_port: Optional[int] = None
    socks_proxy_port: Optional[int] = None


@dataclass
class EnterpriseConfig:
    """Layer 3: 企业Managed Settings - 不可被低层覆盖"""
    disable_bypass_mode: bool = False            # 禁用bypassPermissions
    allow_managed_permission_rules_only: bool = False  # 用户/项目规则被忽略
    allow_managed_hooks_only: bool = False        # 用户/项目Hook被忽略
    strict_known_marketplaces: list[str] = field(default_factory=list)
    enforce_available_models: list[str] = field(default_factory=list)
    allowed_mcp_servers: list[str] = field(default_factory=list)
    denied_mcp_servers: list[str] = field(default_factory=list)


@dataclass
class PermissionDecision:
    """权限评估结果"""
    action: RuleAction
    reason: str = ""
    layer: str = ""        # 哪一层做出的决策
    modified_input: Optional[dict] = None  # Hook修改后的输入
