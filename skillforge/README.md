# SkillForge

> **企业通用化AI编程能力框架** — 将Claude Code已验证的12个核心架构模式抽离为独立、可移植、可组合的运行时框架。任何组织都能用它构建自己的AI编程Agent系统。

## 🎯 这是什么

SkillForge把Claude Code的核心运行时能力**独立出来**，封装为一个完整的Python框架，包含：

- **10个核心引擎模块** — Agent Loop、Hook系统、权限防御、上下文压缩、技能加载、工具发现、Fallback链、Git隔离、Workflow DSL、Agent定义
- **SDK层** — 会话管理、工具注册、多Provider适配、事件总线
- **CLI层** — 命令行接口
- **插件体系** — Convention-over-Config自动发现
- **企业配置模板** — strict/lax/sandbox/managed

## ✨ 核心能力（从Claude Code抽离）

| 能力 | 模块 | 说明 |
|------|------|------|
| **Agent Loop + Hook** | `core/agent_loop.py` + `core/hook_system.py` | 在LLM推理→工具执行循环的每个节点插入事件Hook，把简单ReAct循环变成可编程运行时框架 |
| **渐进式技能加载** | `core/skill_loader.py` | 三级加载（元数据→核心→参考），虚拟内存式Token管理 |
| **6层权限防御** | `core/permission.py` | Mode→Rules→Enterprise→Sandbox→Hook→Hierarchy纵深防御 |
| **asyncRewake异步审查** | `core/hook_system.py` | PostToolUse/Stop Hook异步执行后重新唤醒Agent |
| **Convention-over-Config** | `core/plugin_system.py` | 文件位置即注册，零构建步骤 |
| **ToolSearch动态发现** | `core/tool_search.py` | 工具描述超10%预算时延迟加载，按需搜索 |
| **Fallback Model Chain** | `core/fallback_chain.py` | 多Provider多模型按序fallback，错误分类决定重试 |
| **Workflow DSL编排** | `core/workflow_dsl.py` | agent()/parallel()/pipeline()/phase()组合原语 |
| **Git-First隔离** | `core/worktree.py` | Worktree作为Agent隔离边界 |
| **Compaction压缩引擎** | `core/compaction.py` | 上下文超限自动压缩+防抖+PreCompact Hook |
| **Markdown Agent定义** | `core/agent_definition.py` | .md文件+frontmatter声明Agent，description作触发引擎 |
| **Tool(param:value)权限** | `models/permission_schema.py` | 参数级粒度的工具权限匹配 |

## 🚀 快速开始

### 安装

```bash
cd skillforge
pip install -e .
```

### Python SDK使用

```python
from skillforge import SkillForge

# 创建框架实例（自动发现plugins/目录下的插件）
forge = SkillForge.create(
    working_directory=".",
    settings_path="config/settings-strict.json",
    model="sonnet",
)

# 运行Agent
result = forge.run("帮我修复登录bug")
print(result["output"])

# 用指定Agent运行
result = forge.run_with_agent("bug-tracer", "追踪支付API的500错误")

# 查看状态
status = forge.status()
```

### CLI使用

```bash
# 交互式会话
skillforge run --model sonnet --permission auto

# 单次命令
skillforge run -p "修复用户登录bug"

# 查看状态（已加载的插件/Agent/技能）
skillforge status

# 列出插件
skillforge plugin list

# 热重载技能
skillforge reload
```

## 📦 通过Skills和Agent使用

### 自定义Skill（放入skills/目录即可）

```
my-project/skills/api-testing/
  SKILL.md          ← 描述+触发条件
  references/       ← 详细文档（按需加载）
  scripts/          ← 可执行脚本（不进上下文）
```

```yaml
# SKILL.md
---
name: API Testing
description: This skill should be used when the user asks to "test an API", "verify endpoints", "check API responses"
---
# API Testing Skill
...方法论...
```

运行时自动发现并激活：`forge.run("帮我测试支付API")` → 自动激活api-testing技能

### 自定义Agent（放入agents/目录即可）

```yaml
# agents/payment-tester.md
---
name: payment-tester
description: Use this agent when testing payment-related APIs
model: sonnet
color: green
tools: Bash(curl:*), Read, Grep, Write
---
You are an expert payment API tester...
```

手动或自动路由：`forge.run_with_agent("payment-tester", "测试退款流程")`

## 🏢 企业部署

### 配置层级（优先级从高到低）

```
Enterprise MDM (managed-settings.json, 不可覆盖)
  ↓
User settings (~/.skillforge/settings.json)
  ↓
Project settings (.skillforge/settings.json)
```

### 4种配置模板

| 模板 | 场景 |
|------|------|
| `config/settings-strict.json` | 企业严格：禁用bypass、Bash需审批、网络隔离 |
| `config/settings-lax.json` | 开发宽松：自动接受编辑、宽松Bash权限 |
| `config/settings-sandbox.json` | 沙箱隔离：所有Bash沙箱执行、网络白名单 |
| `config/managed-settings.json` | MDM企业层：锁定模型、MCP、市场源 |

详见 [examples/enterprise_deploy/README.md](examples/enterprise_deploy/README.md)

## 🏗️ 架构

```
┌─────────────────────────────────────────────────────────────┐
│                    SkillForge Runtime                        │
│  ┌───────────┐ ┌───────────┐ ┌───────────┐ ┌────────────┐  │
│  │ AgentLoop │ │ HookSystem │ │ Permission │ │ Compaction │  │
│  └───────────┘ └───────────┘ └───────────┘ └────────────┘  │
│  ┌───────────┐ ┌───────────┐ ┌───────────┐ ┌────────────┐  │
│  │ SkillLoad │ │ ToolSearch │ │ FallbackCh │ │  Worktree  │  │
│  └───────────┘ └───────────┘ └───────────┘ └────────────┘  │
│  ┌───────────┐ ┌───────────┐ ┌──────────────────────────┐    │
│  │ Workflow  │ │ AgentDef  │ │   Plugin System          │    │
│  └───────────┘ └───────────┘ └──────────────────────────┘    │
└─────────────────────────────────────────────────────────────┘
```

## 🧪 测试

```bash
cd skillforge
python -m pytest tests/ -v

# 集成测试
python tests/test_integration.py
```

## 📁 项目结构

```
skillforge/
├── src/
│   ├── core/              # 10个核心引擎模块
│   ├── sdk/               # 对外API层
│   ├── cli/               # 命令行接口
│   ├── models/            # 数据模型(5个schema)
│   └── skillforge.py      # 顶层门面
├── plugins/               # 内置企业插件(bug-fix, test-gen)
├── config/                # 企业配置模板(4种)
├── examples/              # 示例(custom agent/skill/hook/企业部署)
├── tests/                 # 测试
└── pyproject.toml
```

## 🎓 设计哲学

1. **Agent是独立子进程而非函数调用** — 每个Agent有自己的上下文、模型、工具集、系统提示
2. **权限是架构骨架而非覆盖层** — 6层纵深防御塑造整个运行时行为
3. **事件驱动扩展不改核心** — Hook系统在不修改核心代码的前提下实现行为可编程性
4. **上下文窗口是一等约束** — 所有设计围绕Token预算
5. **默认安全、显式放行** — 逆向安全思维，企业层可锁定低层不可放宽
6. **每个故障都有自动恢复** — fallback链、压缩防抖、凭证刷新

## 📄 License

MIT
