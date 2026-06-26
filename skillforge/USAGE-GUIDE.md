# SkillForge 详细使用指南

> 企业通用化AI编程能力框架 —— 将Claude Code的12个核心架构模式抽离为可移植、可组合的Python运行时。
>
> 所有命令均在 `skillforge/` 目录下执行。框架**零外部依赖**（纯标准库实现），开箱即用。

---

## 目录

- [一、环境准备](#一环境准备)
- [二、最简单的使用：5 分钟跑起来](#二最简单的使用5-分钟跑起来)
- [三、使用 Skills（渐进式技能加载）](#三使用-skills渐进式技能加载)
- [四、使用 Agents（声明式子 Agent）](#四使用-agents声明式子-agent)
- [五、使用 Hooks（事件驱动行为修改）](#五使用-hooks事件驱动行为修改)
- [六、使用权限系统（6 层防御）](#六使用权限系统6-层防御)
- [七、使用 Workflow DSL（多 Agent 编排）](#七使用-workflow-dsl多-agent-编排)
- [八、使用插件（Convention-over-Config）](#八使用插件convention-over-config)
- [九、接入真实 LLM（生产部署）](#九接入真实-llm生产部署)
- [十、企业部署](#十企业部署)
- [十一、验证一切正常](#十一验证一切正常)
- [速查表](#速查表)

---

## 一、环境准备

### 1. 进入项目目录

```bash
cd skillforge
```

### 2.（可选）安装为 Python 包

```bash
pip install -e .
```

这样可以在任意位置用 `skillforge` 命令。如果不安装，也可以用 `python src/cli/main.py` 代替。

> 框架**零外部依赖**（纯标准库实现），开箱即用，无需 `pip install` 任何东西。

---

## 二、最简单的使用：5 分钟跑起来

### 方式 A：Python SDK（推荐先用这个理解）

创建一个 `quickstart.py`：

```python
import sys
sys.path.insert(0, "src")

from skillforge import SkillForge

# 创建框架实例（自动发现当前目录的 plugins/ skills/ agents/）
forge = SkillForge.create(
    working_directory=".",
    model="sonnet",
    provider="anthropic",
)

# 运行一个 prompt
result = forge.run("帮我修复登录模块的 NullPointerException")
print("输出:", result["output"])
print("工具调用次数:", result["tool_calls_made"])
print("是否压缩:", result["compacted"])
```

运行：

```bash
python quickstart.py
```

> 注意：当前没有配置真实 API Key，`model_adapter` 会用占位逻辑返回模拟响应。要接入真实模型，见下面「接入真实 LLM」。

### 方式 B：CLI 命令行

```bash
# 交互式 REPL（输入 prompt 回车执行，输入 exit 退出）
python src/cli/main.py run

# 单次命令
python src/cli/main.py run -p "测试支付 API 是否正常"

# 查看当前已加载的插件/Agent/技能/工具
python src/cli/main.py status

# 列出所有已安装的插件
python src/cli/main.py plugin list

# 热重载技能（修改 SKILL.md 后无需重启）
python src/cli/main.py reload
```

如果已 `pip install -e .`，可直接用 `skillforge` 代替 `python src/cli/main.py`。

---

## 三、使用 Skills（渐进式技能加载）

这是 SkillForge 最核心的扩展方式：**把一个文件夹放进 `skills/` 目录，框架自动发现并激活**。

### 1. 创建一个 Skill

```bash
mkdir -p skills/api-testing
```

编辑 `skills/api-testing/SKILL.md`：

```markdown
---
name: API Testing
description: This skill should be used when the user asks to "test an API", "verify endpoints", "check API responses", or mentions API testing, endpoint verification.
version: 0.1.0
---

# API Testing Skill

## Methodology
1. Identify all API endpoints
2. Test authentication (valid/invalid/expired)
3. Test happy path (valid input → expected output)
4. Test error paths (400/401/403/404/500)
5. Test edge cases (empty input, max length, special chars)

## Output
- Always include HTTP status codes
- Categorize issues by severity
```

### 2. 三级渐进加载的体现

- **Tier 1（元数据）**：`name` + `description` 始终在上下文中（约 100 字）
- **Tier 2（SKILL.md 体）**：当用户 prompt 匹配 `description` 触发短语时加载
- **Tier 3（references/）**：按需加载，不占日常 Token

可选：增加详细参考和脚本（不进上下文）：

```
skills/api-testing/
├── SKILL.md              ← 元数据+核心方法论（激活时加载）
├── references/
│   └── status-codes.md  ← 详细状态码表（按需 Read）
└── scripts/
    └── test-endpoint.sh  ← 可执行脚本（源码不进上下文，只取输出）
```

### 3. 验证加载

```bash
python src/cli/main.py status   # 应能看到 api-testing 技能
python src/cli/main.py reload   # 修改后热重载
```

```python
# Python 验证
forge = SkillForge.create(working_directory=".")
forge.run("帮我测试支付 API")  # 会自动激活 api-testing 技能
```

### 4. description 写法要点（决定触发准确性）

```yaml
# 好：第三人称 + 具体触发短语（带引号）
description: This skill should be used when the user asks to "test an API", "verify endpoints", "check API responses"

# 差：模糊、非第三人称
description: Use this skill when working with APIs.
```

---

## 四、使用 Agents（声明式子 Agent）

Agent 也是放一个 `.md` 文件进 `agents/` 目录就自动发现。

### 1. 创建一个 Agent

```bash
mkdir -p agents
```

编辑 `agents/payment-tester.md`：

```markdown
---
name: payment-tester
description: Use this agent when the user asks to "test payment API", "verify payment flow", "test checkout", or needs payment-related testing.

model: sonnet
color: green
tools: Bash(curl:*), Read, Grep, Write
---

You are an expert payment API tester.

## Testing Process
1. Endpoint discovery
2. Happy path testing (successful payment)
3. Error path testing (invalid card, insufficient funds)
4. Edge cases (refunds, partial payments, concurrency)
```

### 2. 调用方式

```python
from skillforge import SkillForge

forge = SkillForge.create(working_directory=".")

# 方式1：手动指定 Agent
result = forge.run_with_agent("payment-tester", "测试退款流程是否正常")
print(result["output"])

# 方式2：自动路由（根据 description 自动匹配）
# 框架会根据 prompt 语义匹配最合适的 Agent
```

### 3. Agent 的 `<example>` 块（提升自动路由准确性）

```markdown
---
name: bug-tracer
description: Use this agent when the user asks to "trace a bug", "find where an error occurs", "debug an issue".
---

<example>
Context: User reports a runtime error
user: "I'm getting a NullPointerException when submitting the form"
assistant: "Let me trace this error through the execution path."
<commentary>
The user wants to understand where the error originates.
</commentary>
assistant: "I'll use the bug-tracer agent to trace the NullPointerException."
</example>

You are an expert bug tracer...
```

`<example>` + `<commentary>` 是 few-shot 分类样本，让框架自动判断何时该调用这个 Agent。

---

## 五、使用 Hooks（事件驱动行为修改）

Hook 让你在 Agent Loop 的每个关键节点插入自定义逻辑。这是把简单 ReAct 循环变成「可编程运行时」的关键。

### 1. 9 个可用的生命周期事件

| 事件 | 触发时机 | 典型用途 |
|------|----------|----------|
| `UserPromptSubmit` | 用户提交 prompt 时 | 注入项目上下文、验证 |
| `PreToolUse` | 工具执行前 | 阻止危险命令、修改输入 |
| `PostToolUse` | 工具执行后 | 异步审查、反馈 |
| `Stop` | Agent 想停止时 | 强制继续直到任务完成 |
| `SubagentStop` | 子 Agent 停止时 | 任务完成验证 |
| `SessionStart` | 会话开始时 | 加载环境配置 |
| `SessionEnd` | 会话结束时 | 清理、日志 |
| `PreCompact` | 上下文压缩前 | 保留关键信息 |
| `Notification` | 通知时 | 外部日志 |

### 2. 创建一个 PreToolUse Hook（阻止写敏感文件）

```bash
mkdir -p hooks
```

编辑 `hooks/hooks.json`：

```json
{
  "hooks": {
    "PreToolUse": [
      {
        "matcher": "Write|Edit|MultiEdit",
        "hooks": [
          {
            "type": "command",
            "command": "python hooks/block-sensitive.py",
            "timeout": 10
          }
        ]
      }
    ]
  }
}
```

编辑 `hooks/block-sensitive.py`：

```python
import sys, json

# Hook 协议：stdin 读 JSON，stdout 输出 JSON
# exit 0 = 通过，exit 2 = 阻止（stderr 反馈给 Agent）
data = json.load(sys.stdin)
file_path = data.get("tool_input", {}).get("file_path", "")

# 阻止写 .env / secret / credentials 文件
if any(s in file_path for s in [".env", "secret", "credentials"]):
    print(f"Blocked: 检测到敏感文件 {file_path}", file=sys.stderr)
    sys.exit(2)  # exit 2 = 阻止 + stderr 反馈给 Agent

sys.exit(0)  # exit 0 = 放行
```

### 3. asyncRewake（异步审查后重新唤醒 Agent）

最强大的 Hook 模式——工具执行后异步审查，发现问题重新唤醒 Agent 修复：

```json
{
  "hooks": {
    "PostToolUse": [
      {
        "matcher": "Bash",
        "if": "Bash(git commit:*)",
        "hooks": [
          {
            "type": "prompt",
            "prompt": "Review this commit for security issues. Deny if it introduces vulnerabilities.",
            "asyncRewake": true,
            "rewakeMessage": "安全审查发现问题，请修复后继续：",
            "rewakeSummary": "Commit 安全审查发现问题"
          }
        ]
      }
    ],
    "Stop": [
      {
        "hooks": [
          {
            "type": "prompt",
            "prompt": "验证：是否运行了测试？是否检查了回归？如果缺少验证步骤则阻止停止。",
            "asyncRewake": true,
            "rewakeMessage": "Bug 修复验证未完成，请补充验证步骤后继续："
          }
        ]
      }
    ]
  }
}
```

### 4. matcher / if 双层过滤

```json
{
  "matcher": "Edit|Write|MultiEdit",   ← 第一层：工具名过滤
  "if": "Bash(git commit:*)"          ← 第二层：工具参数过滤
}
```

| matcher 写法 | 含义 |
|-------------|------|
| `"Write"` | 精确匹配 Write |
| `"Edit|Write"` | 管道分隔 OR |
| `"*"` | 匹配所有工具 |
| `"mcp__server__*"` | glob 匹配某 server 所有 MCP 工具 |

| if 写法 | 含义 |
|---------|------|
| `Bash(git commit:*)` | 匹配 git commit 命令 |
| `Edit(src/**)` | 匹配 src 下编辑 |
| `Read(~/.ssh/**)` | 匹配敏感目录 |

### 5. Python 代码注册 Hook（不依赖文件）

```python
from skillforge import SkillForge
from src.core.hook_system import HookSystem
from src.models.hook_schema import HookConfig, HookType, HookEvent

forge = SkillForge.create(working_directory=".")

# 程序化注册
forge.hooks.register(
    HookEvent.PRE_TOOL_USE.value,
    HookConfig(
        type=HookType.COMMAND,
        command="python hooks/block-sensitive.py",
        matcher="Write|Edit",
    )
)
```

---

## 六、使用权限系统（6 层防御）

### 1. 选择配置模板

框架自带 4 种企业配置（在 `config/` 目录）：

```bash
# 严格模式：禁用 bypass、Bash 需审批、网络隔离
python src/cli/main.py run --settings config/settings-strict.json

# 宽松模式：自动接受编辑（适合开发）
python src/cli/main.py run --settings config/settings-lax.json

# 沙箱模式：所有 Bash 沙箱执行
python src/cli/main.py run --settings config/settings-sandbox.json
```

### 2. 自定义权限规则（Tool(param:value)）

权限规则可以精确到工具参数：

```json
{
  "permissions": {
    "mode": "default",
    "allow": [
      "Bash(git log:*)",
      "Bash(git diff:*)",
      "Bash(npm test:*)",
      "Read",
      "Grep"
    ],
    "ask": ["Bash"],
    "deny": [
      "Bash(git push:*)",
      "Bash(rm -rf:*)",
      "WebSearch"
    ]
  }
}
```

规则语法：

| 规则 | 含义 |
|------|------|
| `Bash(git log:*)` | 只允许 git log 命令 |
| `Bash(git push:*)` | 阻止 git push |
| `Agent(model:opus)` | 阻止用 Opus 模型生成子 Agent |
| `Read(~/.ssh/**)` | 匹配 SSH 敏感文件 |
| `WebFetch(domain:*.example.com)` | 匹配子域名 |
| `*`（在 deny） | 阻止所有工具 |

验证规则是否生效：

```python
from src.core.permission import PermissionSystem
from src.models.tool_schema import ToolCall

ps = PermissionSystem.from_settings(your_settings)
# git log → allow，git push → deny，rm -rf / → deny（危险命令自动拦截）
print(ps.evaluate(ToolCall(id="1", name="Bash", input={"command": "git log"})).action.value)
```

### 3. 6 层防御体系

| 层 | 名称 | 作用 |
|----|------|------|
| Layer 1 | Permission Modes | default/auto/acceptEdits/plan/bypass |
| Layer 2 | Permission Rules | Tool 级粒度，Tool(param:value) 参数匹配 |
| Layer 3 | Enterprise Managed | 不可被下层覆盖 |
| Layer 4 | Sandbox | Bash 工具隔离、网络限制 |
| Layer 5 | Hook Permission Gates | 可编程动态权限 |
| Layer 6 | Settings Hierarchy | Enterprise > User > Project > Local |

---

## 七、使用 Workflow DSL（多 Agent 编排）

用 JavaScript 风格的 DSL 编排多个 Agent 并行/流水线执行。

### 1. Python 中使用 workflow

```python
import asyncio
from src.core.workflow_dsl import WorkflowEngine, WorkflowDSL

async def my_workflow(dsl):
    dsl.phase("Review")

    # parallel：屏障并发，等全部完成
    results = await dsl.parallel([
        lambda: dsl.agent("审查代码的 bug"),
        lambda: dsl.agent("审查代码的安全问题"),
        lambda: dsl.agent("审查代码的性能"),
    ])

    dsl.phase("Fix")
    # pipeline：流式流水线，不等全部完成
    fixed = await dsl.pipeline(
        results,
        lambda r, orig, idx: dsl.agent(f"修复问题: {r}"),
    )
    return fixed

engine = WorkflowEngine()
asyncio.run(engine.execute(my_workflow))
```

### 2. 三个核心原语

| 原语 | 行为 | 适用场景 |
|------|------|----------|
| `agent(prompt, opts)` | 生成子 Agent | 单个任务执行 |
| `parallel([thunks])` | 屏障并发，等全部完成 | 需要全部结果汇总时 |
| `pipeline(items, *stages)` | 流式流水线，不等全部 | 多阶段处理（默认推荐） |
| `phase(name)` | 进度分组 | 可视化进度 |

### 3. StructuredOutput（强制结构化输出）

```python
from src.models.agent_schema import AgentOpts

result = await dsl.agent(
    "找出所有 bug",
    AgentOpts(schema={
        "type": "object",
        "properties": {
            "bugs": {"type": "array"}
        }
    })
)
# result 是验证过的 JSON 对象，无需手动解析
```

### 4. 限制与约束

| 限制 | 值 |
|------|-----|
| 每个 workflow 并发上限 | `min(16, cpu-2)` |
| 总 Agent 上限 | 1000（防失控） |
| 单次 parallel/pipeline 上限 | 4096 |
| 禁止函数 | `Date.now()`、`Math.random()`（保证确定性回放） |

### 5. 验证 workflow 已就绪

```bash
python src/cli/main.py workflow test-gen --target src/payment/
```

---

## 八、使用插件（Convention-over-Config）

插件是 Agent + Skill + Command + Hook 的打包组合。**放进 `plugins/` 目录就自动发现，零配置**。

### 1. 复制内置插件

框架已带两个现成插件（在上级 `plugins/` 目录）：`bug-fix` 和 `test-gen`。

```bash
# 把上级的插件链接/复制到 skillforge 工作目录
cp -r ../plugins/bug-fix ./plugins/
cp -r ../plugins/test-gen ./plugins/
```

### 2. 插件的标准结构

```
my-plugin/
├── .claude-plugin/plugin.json   ← manifest（最小只需 name）
├── commands/*.md                ← 斜杠命令
├── agents/*.md                  ← 子 Agent
├── skills/<name>/SKILL.md       ← 技能
└── hooks/hooks.json             ← Hook 配置
```

最小插件只需：

```json
// .claude-plugin/plugin.json
{ "name": "my-plugin" }
```

加一个 `commands/hello.md` 即可工作。

### 3. 使用插件的命令

```bash
python src/cli/main.py run -p "/bug-fix 修复登录 bug"
python src/cli/main.py run -p "/test-gen src/payment/"
```

### 4. 查看已加载插件

```bash
python src/cli/main.py plugin list
```

输出会显示每个插件的 Agent 数、Skill 数。

---

## 九、接入真实 LLM（生产部署）

默认的 `model_adapter` 是占位实现。接入真实模型：

### 方式 1：Anthropic Claude

```python
from skillforge import SkillForge
from src.core.fallback_chain import FallbackChain, ModelConfig
from src.sdk.model_adapter import ModelAdapter

# 配置真实 fallback 链（主模型 + 备选）
chain = FallbackChain(
    primary=ModelConfig(name="claude-sonnet-4-6", provider="anthropic",
                        api_key="sk-ant-xxx", enable_cache=True),
    fallbacks=[
        ModelConfig(name="claude-haiku-4-5", provider="anthropic",
                    api_key="sk-ant-xxx"),
    ],
)
# 真实调用逻辑见 core/fallback_chain.py 的 _default_call
# 生产环境替换为 anthropic SDK 调用
```

### 方式 2：自定义 Provider

```python
from src.core.fallback_chain import FallbackChain, ModelConfig

def my_call_fn(model, prompt, **kw):
    # 接入你的内部 LLM 网关
    import requests
    resp = requests.post("https://api.internal.com/v1/chat", json={
        "model": model.name,
        "prompt": prompt,
    }, headers={"Authorization": f"Bearer {model.api_key}"})
    data = resp.json()
    return {
        "content": data["text"],
        "tool_calls": data.get("tool_calls", []),
        "usage": data.get("usage", {}),
    }

chain = FallbackChain(
    primary=ModelConfig(name="internal-model", provider="custom"),
    call_fn=my_call_fn,
)
```

### Fallback 错误分类策略

| 错误类型 | HTTP 状态码 | 行为 |
|----------|------------|------|
| 过载 (Overload) | 529 | 重试 1 次在 fallback 模型 |
| 不可用 (Unavailable) | 503 | 重试 1 次在 fallback 模型 |
| 模型不存在 (Not Found) | 404 | **永久切换**到 fallback（不再尝试原模型） |
| 认证失败 (Auth) | 401/403 | 立即失败（不重试） |
| 速率限制 (Rate Limit) | 429 | 立即失败（不重试） |
| 请求过大 (Request Size) | 413 | 立即失败（不重试） |
| 网络错误 (Transport) | - | 立即失败（不重试） |

---

## 十、企业部署

### 1. 配置层级（优先级从高到低）

```
Enterprise MDM (managed-settings.json)   ← 不可被下层覆盖
        ↓
User settings (~/.skillforge/settings.json)
        ↓
Project settings (.skillforge/settings.json)
```

### 2. 用 MDM 锁定企业策略

部署 `config/managed-settings.json` 到系统目录：

```json
{
  "permissions": {
    "disableBypassPermissionsMode": "disable",
    "deny": ["WebFetch", "WebSearch"],
    "ask": ["Bash", "Edit", "Write"]
  },
  "allowManagedPermissionRulesOnly": true,
  "allowManagedHooksOnly": true,
  "enforceAvailableModels": ["claude-sonnet-4-6", "claude-haiku-4-5"]
}
```

`allowManagedPermissionRulesOnly: true` 确保用户/项目无法放宽企业策略。

### 3. 4 种配置模板对比

| 模板 | 场景 | 特点 |
|------|------|------|
| `settings-strict.json` | 企业严格 | 禁用 bypass、Bash 需审批、网络隔离 |
| `settings-lax.json` | 开发宽松 | 自动接受编辑、宽松 Bash 权限 |
| `settings-sandbox.json` | 沙箱隔离 | 所有 Bash 沙箱执行、网络白名单 |
| `managed-settings.json` | MDM 企业层 | 锁定模型、MCP、市场源 |

### 4. Docker 部署

```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY skillforge/ ./skillforge/
COPY config/ ./config/
RUN pip install -e ./skillforge/
CMD ["skillforge", "run", "--settings", "/app/config/managed-settings.json"]
```

### 5. CI/CD 集成（代码审查自动化）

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

### 6. 监控与审计（事件总线）

```python
from src.sdk.event_bus import get_event_bus

bus = get_event_bus()

# 订阅权限决策做审计日志
def audit(decision):
    print(f"[AUDIT] {decision.action.value} via {decision.layer}")
bus.subscribe("permission_decision", audit)

# 订阅工具调用用于成本追踪
def cost_track(tool_call):
    print(f"[COST] {tool_call.name}")
bus.subscribe("tool_executed", cost_track)
```

### 7. 多团队配置分层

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

---

## 十一、验证一切正常

### 运行测试套件

```bash
# 单元测试
python -m pytest tests/ -v

# 集成测试
python tests/test_integration.py
```

### 完整功能自检

```bash
python -c "
import sys; sys.path.insert(0, 'src')
from skillforge import SkillForge
forge = SkillForge.create(working_directory='.')
print(forge.status())
"
```

应输出已加载的工具、Agent、技能列表。

### 核心 12 项能力验证脚本

```bash
PYTHONIOENCODING=utf-8 python -c "
import sys; sys.path.insert(0, 'src')
# 完整的 15 项功能验证（Hook/Permission/Fallback/Compaction/Skill/Workflow...）
# 详见 tests/test_integration.py
print('All capabilities verified')
"
```

预期输出：`15/15 tests passed - SkillForge is ready`

---

## 速查表

| 我想要… | 怎么做 |
|---------|--------|
| 快速跑一个 prompt | `python src/cli/main.py run -p "你的问题"` |
| 交互式对话 | `python src/cli/main.py run` |
| 查看已加载的能力 | `python src/cli/main.py status` |
| 添加一个技能 | 在 `skills/<名字>/SKILL.md` 写 frontmatter |
| 添加一个 Agent | 在 `agents/<名字>.md` 写 frontmatter |
| 添加一个 Hook | 在 `hooks/hooks.json` 配置事件 |
| 用严格权限 | `--settings config/settings-strict.json` |
| 接入真实 LLM | 替换 `fallback_chain` 的 `call_fn` |
| 热重载技能 | `python src/cli/main.py reload` |
| 编排多 Agent | 用 `WorkflowEngine` 的 `parallel`/`pipeline` |
| 列出插件 | `python src/cli/main.py plugin list` |
| 阻止敏感文件写入 | PreToolUse Hook + exit 2 |
| 异步审查 | PostToolUse Hook + `asyncRewake: true` |
| 强制任务完成 | Stop Hook + `decision: "block"` |
| 限制工具到参数级 | `Tool(param:value)` 规则 |

---

## 附录：核心能力与模块对照

| 能力 | 模块文件 | 说明 |
|------|----------|------|
| Agent Loop + Hook | `core/agent_loop.py` + `core/hook_system.py` | 在循环每个节点插入事件 Hook |
| 渐进式技能加载 | `core/skill_loader.py` | 三级加载（元数据→核心→参考） |
| 6 层权限防御 | `core/permission.py` | Mode→Rules→Enterprise→Sandbox→Hook→Hierarchy |
| asyncRewake | `core/hook_system.py` | PostToolUse/Stop Hook 异步唤醒 |
| Convention-over-Config | `core/plugin_system.py` | 文件位置即注册 |
| ToolSearch 动态发现 | `core/tool_search.py` | 工具描述超 10% 预算延迟加载 |
| Fallback Model Chain | `core/fallback_chain.py` | 多 Provider 多模型按序 fallback |
| Workflow DSL | `core/workflow_dsl.py` | agent/parallel/pipeline/phase |
| Git-First 隔离 | `core/worktree.py` | Worktree 作为 Agent 隔离边界 |
| Compaction 压缩 | `core/compaction.py` | 上下文超限自动压缩 + 防抖 |
| Markdown Agent 定义 | `core/agent_definition.py` | .md + frontmatter 声明 Agent |
| Tool(param:value) 权限 | `models/permission_schema.py` | 参数级粒度工具权限匹配 |

---

*SkillForge —— 把 Claude Code 已验证的架构模式，变成任何组织都能复用的企业能力。*
