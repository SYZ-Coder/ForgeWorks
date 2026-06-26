# 平台级 Agent 跨平台适配说明

> QA Loop 多 Agent 系统在三家的能力差异（**诚实说明**）。

## 核心结论：能力分三档

平台级 Loop Agent 的「并行多 Agent 编排」能力，三家有**本质差异**：

| 能力 | Claude Code | Cursor | Codex CLI |
|------|-------------|--------|-----------|
| **真·并行子 Agent** | ✅ 原生支持（Agent tool 可 spawn 独立 Agent 并行） | ❌ 单 Agent 顺序执行 | ❌ 单 Agent 顺序执行 |
| **Agent 间结构化通信** | ✅ findings 列表传递 | ⚠️ 自己产出自消费 | ⚠️ 自己产出自消费 |
| **Loop 收敛** | ✅ 引擎驱动收敛 | ⚠️ AI 自觉按协议走 | ⚠️ AI 自觉按协议走 |
| **质量门禁** | ✅ 代码强制 | ⚠️ 提示约束 | ⚠️ 提示约束 |
| **防失控上限** | ✅ max_iterations 硬约束 | ⚠️ 靠 AI 自觉 | ⚠️ 靠 AI 自觉 |

## 三家的本质区别

### Claude Code —— 真·多 Agent 并行（最强）
- `qa-orchestrator` 通过 Agent tool **真正 spawn** 3 个独立子 Agent
- 子 Agent 有**各自的上下文窗口、工具集、模型**
- 可以**并行**（review + bug-hunt 同时跑）
- 子 Agent 间用**结构化 JSON** 通信（reviewer 返回 findings → fixer 接收）
- Python 引擎 `qa_loop.py` 可**强制** max_iterations、检测收敛、升级

**这是唯一能真正实现「并行多 Agent」的工具。**

### Cursor —— 单 Agent 执行多步协议（适配版）
- Cursor 是**单 Agent**，无法 spawn 独立并行子 Agent
- 适配方式：`qa-loop.mdc` 规则**指导这一个 AI 按 loop 协议顺序执行**
- AI 自己依次完成 review→fix→test（应用各技能方法论）
- **优点**：零额外配置，编辑代码时自动可用
- **局限**：非真并行，门禁靠 AI 自觉而非强制

### Codex CLI —— 同 Cursor（适配版）
- Codex 也是单 Agent，把 QA Loop 协议写进 `AGENTS.md`
- Codex 启动时加载，在请求中按协议走
- **优点**：始终加载，无需触发
- **局限**：同 Cursor，单 Agent 顺序执行

## 适配文件清单

| 工具 | 文件 | 机制 |
|------|------|------|
| **Claude Code** | `platform-agent/agents/*.md`（4个）+ `qa_loop.py` | 真·并行子 Agent + 强制门禁 |
| **Cursor** | `cross-platform/cursor/rules/qa-loop.mdc` | 单 Agent 按 loop 协议执行 |
| **Codex** | `cross-platform/codex/AGENTS.md`（QA Loop section） | 总加载，按协议执行 |

## 选型建议

| 你的场景 | 推荐 |
|---------|------|
| 需要真·并行、强制门禁、CI/CD 自动化 | **Claude Code** + `qa_loop.py` |
| 日常 Cursor 开发，要 QA loop 指导 | **Cursor** `.mdc` |
| Codex CLI 工作流，始终要 QA 指导 | **Codex** `AGENTS.md` |
| 三家混用 | 全装（方法论一致，触发各自适配） |

## 关键洞察

**方法论（review→fix→test 的 loop 思想）三家通用**，但**编排能力（并行 spawn、强制门禁）只有 Claude Code 真正具备**。Cursor/Codex 的适配版是"让单个 AI 按 loop 协议工作"，质量取决于 AI 自觉执行协议的程度。

如果你要**强制、可审计、真并行**的 QA Loop，用 Claude Code + Python 引擎。如果你要**轻量、嵌入日常编码**的 QA 指导，Cursor/Codex 适配版够用。
