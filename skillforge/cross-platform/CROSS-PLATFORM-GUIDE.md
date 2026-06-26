# 跨平台使用指南：19 个技能在 Claude Code / Cursor / Codex / opencode 中的使用

> 这 19 个 AI 编程技能（覆盖需求→设计→开发→审核→测试→bug修复→回归→上线→复盘全 SDLC）的方法论内容**完全通用**，可在 Claude Code、Cursor、OpenAI Codex CLI、opencode 四家工具中使用。本文档说明如何适配与使用。

---

## 一、兼容性总览

| 工具 | 文件格式 | 触发方式 | 适配目录 | 适配工作量 |
|------|----------|----------|----------|-----------|
| **Claude Code** | `SKILL.md` + YAML frontmatter | 自动语义匹配 description | `cross-platform/claude-code/` | 零（原生） |
| **Cursor** | `.cursor/rules/*.mdc` + frontmatter | globs 文件匹配 / alwaysApply / description | `cross-platform/cursor/rules/` | 改 frontmatter |
| **Codex CLI** | `AGENTS.md`（纯 markdown） | 总是加载（全局指令） | `cross-platform/codex/` | 合并到一个文件 |
| **opencode** | `AGENTS.md`（纯 markdown） | 总是加载（全局指令） | `cross-platform/opencode/` | 合并到一个文件 |

**核心原理**：四家工具都理解 markdown 正文（方法论、模式库、检查清单），唯一差异在「文件格式」和「触发/加载机制」。Claude Code 支持三级渐进加载（最省 Token），Cursor 按 globs 整体加载，Codex/opencode 全量 always-on——但**正文内容一致**。

### 19 个技能（四平台通用）

**7 个原子测试/质量技能**：Code Review Checklist · Test Strategy · Acceptance Testing · Integration Testing · Edge Case Hunting · Bug Hunting · Security Patterns

**6 个生命周期扩展技能**：Requirement Analysis · Design & API Design · Implementation Guide · Regression Acceptance · Release Ops · Change Impact Analysis

**6 个组合流水线/沉淀技能**：Pre-Merge Quality Pipeline · Bug Resolution Pipeline · Test Pipeline · Feature Release Pipeline · SDLC Orchestrator · Postmortem & Tech Debt

---

## 二、Claude Code 使用（原生支持，零适配）

### 安装
```bash
# 项目级（团队共享，推荐）
mkdir -p .claude/skills
cp -r skillforge/skills/* .claude/skills/

# 或用户级（所有项目可用）
mkdir -p ~/.claude/skills
cp -r skillforge/skills/* ~/.claude/skills/
```

### 触发方式（自动）
Claude Code 自动语义匹配 description，中文也能命中：
- "帮我拆解这个需求" → Requirement Analysis
- "改这个方法会影响哪些地方" → Change Impact Analysis
- "review 这段代码" → Code Review Checklist
- "这个功能从需求做到上线" → SDLC Orchestrator
- "修完确认没破坏别的" → Regression Acceptance

也可手动 `/bug-hunting` 等斜杠命令激活。

### 优势
唯一支持三级渐进加载（元数据~100字常驻 / body<2k 按需 / references 惰性），装 19 个技能平时只占 ~1.9k 字，最省 Token。详见 `cross-platform/claude-code/README.md`。

---

## 三、Cursor 使用（改 frontmatter）

### 安装
```bash
mkdir -p .cursor/rules
cp skillforge/cross-platform/cursor/rules/*.mdc .cursor/rules/
```

### Cursor 的三种触发模式（.mdc frontmatter）

| frontmatter 字段 | 触发条件 | 适用 |
|-----------------|----------|------|
| `alwaysApply: true` | 每次请求都加载 | 不建议（占上下文） |
| `globs: **/*.py` | 编辑匹配文件时自动加载 | **主要用这个** |
| `description: ...` | Agent 自行判断是否拉取 | 备选 |

每个 `.mdc` 已配置好 globs（编辑对应语言/文件自动触发）。想总是可用就把 `alwaysApply` 改 `true`；想限定文件就改 `globs`。

### 验证
打开 Cursor Settings → Rules，应看到 19 个规则（+ qa-loop）。

---

## 四、Codex CLI 使用（AGENTS.md）

### 安装
```bash
# 项目级
cp skillforge/cross-platform/codex/AGENTS.md ./AGENTS.md
# 或全局（所有项目）
cp skillforge/cross-platform/codex/AGENTS.md ~/.codex/instructions.md
```

### 触发方式
Codex 启动时自动读取 `AGENTS.md`，**总是加载**全部 19 个技能。在 prompt 中明确引用更精准：
```
"apply the Bug Hunting skill to this NullPointerException"
"use Change Impact Analysis before refactoring processRefund"
```

### 分层指令
Codex 支持子目录的 `AGENTS.md` 覆盖父目录，可在子目录放更专门的指令。

---

## 五、opencode 使用（AGENTS.md）

### 安装
```bash
# 项目级（团队共享，提交进 repo）
cp skillforge/cross-platform/opencode/AGENTS.md ./AGENTS.md

# 或全局（所有项目）
# macOS/Linux:
mkdir -p ~/.config/opencode
cp skillforge/cross-platform/opencode/AGENTS.md ~/.config/opencode/AGENTS.md
# Windows:
# 放到 %APPDATA%\opencode\AGENTS.md
```

### 触发方式
opencode 启动时自动读取 `AGENTS.md`，**总是加载**全部 19 个技能（和 Codex 机制一致）。项目级覆盖全局。

### opencode 子代理（可选）
opencode 还支持把单个技能作为独立子代理运行——用 `agent.md` 文件 + frontmatter：
```
---
description: <触发短语>
mode: subagent
---
<技能方法论粘贴于此>
```
否则保持全部 19 技能在单个 `AGENTS.md` 里更简单。

---

## 六、四家的关键差异

| 维度 | Claude Code | Cursor | Codex CLI | opencode |
|------|-------------|--------|-----------|----------|
| **加载粒度** | 三级渐进（省 Token） | 整体（globs 触发） | 整体 always-on | 整体 always-on |
| **触发智能** | 自动语义匹配 | 文件 glob 匹配 | 无（总是加载） | 无（总是加载） |
| **技能数量上限** | 受 2% 预算约束 | 无硬限（占上下文） | 无硬限 | 无硬限 |
| **多技能共存** | ✅ 天然支持 | ✅ 多个 .mdc | ✅ 合并 AGENTS.md | ✅ 合并 AGENTS.md |
| **正文内容** | 一致 | 一致 | 一致 | 一致 |
| **脚本支持** | ✅ scripts/ 不进上下文 | ❌ 需手动引用 | ❌ 需手动引用 | ❌ 需手动引用 |
| **子代理** | ✅ Agent 工具 | ❌ | ❌ | ✅ agent.md |

---

## 七、推荐的部署策略

### 个人开发（单工具）
- **Claude Code**：`cp -r skills/* .claude/skills/`
- **Cursor**：`cp cross-platform/cursor/rules/*.mdc .cursor/rules/`
- **Codex/opencode**：`cp cross-platform/<tool>/AGENTS.md ./`

### 团队多工具（Claude Code + Cursor + Codex/opencode 混用）
```
your-project/
├── .claude/skills/          # 19 个 skill 目录（Claude Code 原生）
├── .cursor/rules/           # 20 个 .mdc（Cursor）
├── AGENTS.md                # 合并版（Codex / opencode 通用）
└── skillforge/skills/       # 单一真相源（团队维护方法论）
    └── (从此处分发到上面三处)
```

> **建议**：把 `skillforge/skills/` 作为**单一真相源**维护，改动后分发到 `.cursor/rules/` 和 `AGENTS.md`。方法论只维护一份。Codex 和 opencode 的 `AGENTS.md` 内容通用，可共用一份。

---

## 八、验证清单

- [ ] **Claude Code**: `cp -r skills/* .claude/skills/`，重启后 `/` 看到 19 个技能
- [ ] **Cursor**: `cp cross-platform/cursor/rules/*.mdc .cursor/rules/`，Settings→Rules 看到 19 个
- [ ] **Codex**: `cp cross-platform/codex/AGENTS.md ./`，启动自动加载
- [ ] **opencode**: `cp cross-platform/opencode/AGENTS.md ./`，启动自动加载

测试触发：
- 输入 "帮我拆解这个需求" → Requirement Analysis 应被参考
- 输入 "改这个会影响哪些" → Change Impact Analysis 应被参考
- 输入 "检查安全性" → Security Patterns 应被参考
- 输入 "从需求做到上线" → SDLC Orchestrator 应被参考

---

## 附：文件清单

```
skillforge/cross-platform/
├── claude-code/
│   └── README.md                    # Claude Code 安装+触发说明（19 技能）
├── cursor/
│   └── rules/
│       ├── *.mdc × 20               # Cursor 规则（19 技能 + qa-loop）
├── codex/
│   └── AGENTS.md                    # Codex 合并版指令（19 技能）
└── opencode/
    └── AGENTS.md                    # opencode 合并版指令（19 技能 + 子代理说明）
```

---

*19 个技能的方法论是跨工具通用的——选择适合你工作流的工具，用对应的适配格式即可。Codex 与 opencode 的 AGENTS.md 内容通用，可共用。*
