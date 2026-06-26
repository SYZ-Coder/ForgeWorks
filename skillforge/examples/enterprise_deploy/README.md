# 企业部署示例 - SkillForge

## 1. Python SDK集成

```python
from skillforge import SkillForge

# 使用企业严格配置
forge = SkillForge.create(
    working_directory="/path/to/project",
    settings_path="config/settings-strict.json",
    model="sonnet",
    provider="anthropic",
)

# 运行bug修复
result = forge.run("修复用户登录模块的NullPointerException")
print(result["output"])

# 用指定Agent运行
result = forge.run_with_agent("bug-tracer", "追踪支付API的500错误")
```

## 2. 作为库嵌入现有应用

```python
from skillforge import SkillForge
from skillforge.src.core.hook_system import HookSystem, HookConfig
from skillforge.src.models.hook_schema import HookType

# 创建自定义Hook
hooks = HookSystem()
hooks.register("PreToolUse", HookConfig(
    type=HookType.COMMAND,
    command="python3 /path/to/custom_validator.py",
    matcher="Bash",
    if_condition="Bash(git push:*)",  # 只对git push触发
))

# 集成到现有系统
forge = SkillForge(config=..., settings=..., plugin_dirs=[...])
forge.hooks = hooks  # 替换默认Hook系统
```

## 3. Docker容器化部署

```dockerfile
FROM python:3.11-slim

WORKDIR /app
COPY skillforge/ ./skillforge/
COPY config/ ./config/

# 安装
RUN pip install -e ./skillforge/

# 企业配置
ENV SKILLFORGE_SETTINGS=/app/config/managed-settings.json
ENV SKILLFORGE_MODEL=sonnet

# 运行
CMD ["skillforge", "run", "--settings", "/app/config/managed-settings.json"]
```

## 4. CI/CD集成 (代码审查自动化)

```yaml
# .github/workflows/skillforge-review.yml
name: SkillForge Code Review
on: [pull_request]

jobs:
  review:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - name: Install SkillForge
        run: pip install skillforge
      - name: Run review
        run: |
          skillforge run -p "Review this PR for bugs" \
            --settings config/settings-strict.json
        env:
          ANTHROPIC_API_KEY: ${{ secrets.ANTHROPIC_API_KEY }}
```

## 5. 多团队配置分层

```
company/
├── managed-settings.json          # 企业层(MDM部署, 不可覆盖)
├── team-a/
│   └── .skillforge/
│       ├── settings.json          # 团队A配置
│       └── skills/               # 团队A专属技能
├── team-b/
│   └── .skillforge/
│       ├── settings.json          # 团队B配置
│       └── agents/                # 团队B专属Agent
```

## 6. 监控与可观测性

```python
from skillforge.src.sdk.event_bus import get_event_bus

bus = get_event_bus()

# 订阅权限决策事件用于审计
def audit_log(decision):
    print(f"[AUDIT] {decision.action} - {decision.layer}")

bus.subscribe("permission_decision", audit_log)

# 订阅工具调用用于成本追踪
def cost_track(tool_call):
    print(f"[COST] {tool_call.name}")

bus.subscribe("tool_executed", cost_track)
```
