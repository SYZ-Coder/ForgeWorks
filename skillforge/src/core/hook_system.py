"""hook_system.py - 9事件Hook系统

可编程运行时中间件 - 在Agent Loop每个关键节点插入事件Hook。
支持matcher(工具名)+if(工具参数)双层过滤 + asyncRewake异步唤醒。

这是把简单ReAct循环变成可编程运行时框架的关键。
"""
from __future__ import annotations
import subprocess
import json
from concurrent.futures import ThreadPoolExecutor
from typing import Optional

from ..models.hook_schema import (
    HookConfig, HookEvent, HookInput, HookOutput, HookResult,
    HookType, PermissionDecision, StopDecision,
)


class HookSystem:
    """9事件Hook系统 - 可编程运行时中间件"""

    def __init__(self, max_workers: int = 10):
        # registry: {event_name: [HookConfig, ...]}
        self.registry: dict[str, list[HookConfig]] = {
            e.value: [] for e in HookEvent
        }
        self.executor = ThreadPoolExecutor(max_workers=max_workers)
        self._stop_fire_count = 0
        self._max_stop_firings = 3       # 插件级上限
        self._max_stop_block_cap = 8    # 运行时级上限

    def register(self, event: str, hook: HookConfig):
        """注册Hook - 支持matcher/if双层过滤"""
        if event not in self.registry:
            raise ValueError(f"Unknown hook event: {event}")
        self.registry[event].append(hook)

    def register_from_dict(self, hooks_config: dict):
        """从hooks.json配置注册 - Convention格式"""
        hooks = hooks_config.get("hooks", hooks_config)
        for event_name, hook_groups in hooks.items():
            for group in hook_groups:
                matcher = group.get("matcher", "*")
                if_condition = group.get("if")
                for hook_def in group.get("hooks", []):
                    hook = HookConfig(
                        type=HookType(hook_def.get("type", "command")),
                        command=hook_def.get("command"),
                        prompt=hook_def.get("prompt"),
                        timeout=hook_def.get("timeout", 60),
                        matcher=matcher,
                        if_condition=if_condition,
                        async_rewake=hook_def.get("asyncRewake", False),
                        rewake_message=hook_def.get("rewakeMessage"),
                        rewake_summary=hook_def.get("rewakeSummary"),
                        continue_on_block=hook_def.get("continueOnBlock", False),
                    )
                    self.register(event_name, hook)

    def fire(self, event: str, hook_input: HookInput) -> HookResult:
        """触发事件 - 并行执行所有匹配Hook"""
        hook_input.hook_event_name = event

        # Stop Hook防无限循环检查
        if event == HookEvent.STOP.value:
            if hook_input.stop_hook_active:
                return HookResult()  # 防止递归
            self._stop_fire_count += 1
            if self._stop_fire_count > self._max_stop_firings:
                return HookResult()  # 达到插件级上限, 允许结束

        matching_hooks = self._filter_hooks(event, hook_input)
        if not matching_hooks:
            return HookResult()

        # 并行执行所有匹配Hook
        results = self._parallel_execute(matching_hooks, hook_input)
        return self._merge_results(results, matching_hooks)

    def _filter_hooks(self, event: str, hook_input: HookInput) -> list[HookConfig]:
        """matcher(工具名) + if(工具参数)双层过滤"""
        matching = []
        for hook in self.registry.get(event, []):
            if not self._match_tool_name(hook.matcher, hook_input.tool_name):
                continue
            if hook.if_condition and not self._match_if(hook.if_condition, hook_input):
                continue
            matching.append(hook)
        return matching

    def _match_tool_name(self, matcher: str, tool_name: Optional[str]) -> bool:
        """matcher语法: 精确名|管道OR|通配符|正则"""
        if not tool_name:
            return matcher == "*"
        if matcher == "*":
            return True
        if "|" in matcher:
            # 管道分隔OR: "Edit|Write|MultiEdit"
            return tool_name in matcher.split("|")
        if "*" in matcher:
            # glob: "mcp__server__*"
            import fnmatch
            return fnmatch.fnmatch(tool_name, matcher)
        return matcher == tool_name

    def _match_if(self, if_condition: str, hook_input: HookInput) -> bool:
        """if条件: Tool(param:value) 工具参数过滤

        示例:
            Bash(git commit:*) - 匹配git commit命令
            Edit(src/**)       - 匹配src下编辑
        """
        from ..models.permission_schema import ToolParamRule
        rule = ToolParamRule.parse(if_condition)
        return rule.matches(hook_input.tool_name or "", hook_input.tool_input or {})

    def _parallel_execute(self, hooks: list[HookConfig],
                          hook_input: HookInput) -> list[tuple[HookOutput, HookConfig]]:
        """并行执行所有Hook - Hook间无依赖"""
        future_by_hook = {
            hook: self.executor.submit(self._execute_hook, hook, hook_input)
            for hook in hooks
        }
        results: list[tuple[HookOutput, HookConfig]] = []
        for hook, future in future_by_hook.items():
            try:
                results.append((future.result(), hook))
            except Exception:
                # 单个Hook失败不影响其他Hook
                continue
        return results

    def _execute_hook(self, hook: HookConfig, hook_input: HookInput) -> HookOutput:
        """执行单个Hook"""
        if hook.type == HookType.COMMAND:
            return self._execute_command_hook(hook, hook_input)
        else:
            return self._execute_prompt_hook(hook, hook_input)

    def _execute_command_hook(self, hook: HookConfig,
                              hook_input: HookInput) -> HookOutput:
        """执行command类型Hook (bash脚本)

        协议: JSON stdin, JSON stdout, exit code信号
            exit 0 = 通过(stdout处理)
            exit 2 = 阻止(stderr反馈给Claude)
        """
        input_json = json.dumps(self._input_to_dict(hook_input))
        try:
            proc = subprocess.run(
                hook.command,
                input=input_json,
                capture_output=True,
                text=True,
                timeout=hook.timeout,
                shell=True,
            )
            if proc.returncode == 2:
                # exit 2: 阻止 + stderr反馈
                return HookOutput(
                    permission_decision=PermissionDecision.DENY,
                    additional_context=proc.stderr,
                )
            # exit 0: 处理stdout JSON
            return self._parse_stdout(proc.stdout)
        except subprocess.TimeoutExpired:
            return HookOutput()
        except Exception:
            return HookOutput()

    def _execute_prompt_hook(self, hook: HookConfig,
                              hook_input: HookInput) -> HookOutput:
        """执行prompt类型Hook (LLM驱动)

        比正则更灵活 - 能理解代码语义。
        生产环境应调用真实LLM。这里返回ALLOW作为占位。
        """
        # TODO: 集成ModelAdapter调用LLM做审查
        return HookOutput(permission_decision=PermissionDecision.ALLOW)

    def _input_to_dict(self, hook_input: HookInput) -> dict:
        """HookInput转dict用于JSON序列化"""
        return {
            "session_id": hook_input.session_id,
            "cwd": hook_input.cwd,
            "transcript_path": hook_input.transcript_path,
            "hook_event_name": hook_input.hook_event_name,
            "tool_name": hook_input.tool_name,
            "tool_input": hook_input.tool_input,
            "tool_response": hook_input.tool_response,
            "stop_hook_active": hook_input.stop_hook_active,
            "reason": hook_input.reason,
            "user_prompt": hook_input.user_prompt,
        }

    def _parse_stdout(self, stdout: str) -> HookOutput:
        """解析Hook stdout JSON"""
        if not stdout.strip():
            return HookOutput()
        try:
            data = json.loads(stdout)
        except json.JSONDecodeError:
            return HookOutput()

        hook_specific = data.get("hookSpecificOutput", {})
        decision = hook_specific.get("permissionDecision")
        return HookOutput(
            permission_decision=PermissionDecision(decision) if decision else None,
            updated_input=hook_specific.get("updatedInput"),
            additional_context=hook_specific.get("additionalContext") or data.get("systemMessage"),
            system_message=data.get("systemMessage"),
            decision=StopDecision(data["decision"]) if data.get("decision") else None,
            reason=data.get("reason"),
            reload_skills=hook_specific.get("reloadSkills", False),
        )

    def _merge_results(self, results: list[tuple[HookOutput, HookConfig]],
                       hooks: list[HookConfig]) -> HookResult:
        """合并并行Hook结果"""
        merged = HookResult()
        for output, hook in results:
            merged.merge(output, hook)
        return merged

    def reset_stop_count(self):
        """重置Stop Hook计数 (新turn开始时)"""
        self._stop_fire_count = 0
