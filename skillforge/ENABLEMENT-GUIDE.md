# 在 Claude Code 中启用并验证 SkillForge 技能 — 操作文档

> 把 SkillForge 的 11 个技能（7 原子 + 4 组合）接入 Claude Code，并验证可用。所有命令可直接复制执行。
>
> 适用：Windows (Git Bash) / macOS / Linux。

---

## 目录

- [一、前置准备](#一前置准备)
- [二、启用技能（3 种方式）](#二启用技能3-种方式)
- [三、验证已加载](#三验证已加载)
- [四、触发测试（每个技能说什么话）](#四触发测试每个技能说什么话)
- [五、排查问题](#五排查问题)
- [六、组合技能流水线测试](#六组合技能流水线测试)
- [七、日常使用建议](#七日常使用建议)
- [八、跨平台补充（Cursor/Codex）](#八跨平台补充cursorcodex)
- [附录：技能触发短语速查表](#附录技能触发短语速查表)

---

## 一、前置准备

### 1. 确认技能已就绪

技能源在 `skillforge/skills/`，共 11 个：

```bash
cd skillforge
ls skills/
```

**预期输出（11 个目录）**：
```
acceptance-testing   bug-resolution       code-review-checklist
edge-case-hunting    feature-release      integration-testing
pre-merge-quality    security-patterns    test-pipeline
bug-hunting          test-strategy
```

每个目录下都有 `SKILL.md`（这是 Claude Code 发现技能的标记）：

```bash
find skills -name "SKILL.md" | wc -l
# 预期: 11
```

### 2. 确认 Claude Code 已安装

```bash
claude --version
```

若未安装，见 [Claude Code 官方安装](https://docs.claude.com/claude-code)。

---

## 二、启用技能（3 种方式）

Claude Code 从这几个目录发现技能：
- `.claude/skills/`（项目级，团队共享，进 git）
- `~/.claude/skills/`（用户级，所有项目）

### ✅ 方式 A：软链接（推荐，单一真相源）

保持技能只在 `skillforge/skills/` 维护一份，用软链接让 Claude Code 看见：

```bash
cd claude-code

# 确保目标目录存在
mkdir -p .claude/skills

# 软链接整个 skills 目录
ln -sf skillforge/skills .claude/skills-skillforge

# 或链接到项目根的 .claude/skills/（Claude Code 扫描位置）
# Windows Git Bash 下软链接可能受限，推荐方式 B
```

### ✅ 方式 B：复制（Windows 友好，最稳）

```bash
cd claude-code
mkdir -p .claude/skills
cp -r skillforge/skills/* .claude/skills/

# 验证
ls .claude/skills/
# 应看到 11 个技能目录
```

> 团队共享：把 `.claude/skills/` 提交到 git，所有成员拉取后自动拥有。

### ✅ 方式 C：用户级（所有项目可用）

```bash
# macOS / Linux
cp -r skillforge/skills/* ~/.claude/skills/

# Windows (Git Bash)
cp -r skillforge/skills/* "$USERPROFILE/.claude/skills/"
```

> 用户级技能不进任何项目 git，只在你的机器生效。

---

## 三、验证已加载

### 方法 1：命令行快速验证

```bash
cd claude-code
claude -p "列出所有可用的技能" --allowedTools ""
```

Claude 会列出它"看到"的技能清单。

### 方法 2：交互式会话验证

```bash
claude
```

进入会话后输入：

```
/context
```

查看上下文构成，应包含技能 listing。

### 方法 3：技能自检（框架层）

```bash
cd skillforge
PYTHONIOENCODING=utf-8 python -c "
import sys; sys.path.insert(0, 'src')
from src.core.skill_loader import SkillLoader
loader = SkillLoader(['skills'], context_window=200000)
skills = loader.load_metadata()
print(f'已发现 {len(skills)} 个技能:')
for s in skills:
    print(f'  - {s.name}')
print(f'预算占用: {sum(len(s.to_listing()) for s in skills)} 字符')
"
```

**预期**：发现 11 个技能，预算占用 < 4000 字符（2% 上下文）。

---

## 四、触发测试（每个技能说什么话）

每个技能的 `description` 里有触发短语。下面用真实场景验证自动激活——**不说技能名，只说需求**，看 Claude 是否自动选对技能。

### 测试方法

每条测试用这个格式：

```bash
cd claude-code
claude -p "<下面的测试话术>" --allowedTools "Read,Grep,Glob"
```

### 7 个原子技能的触发测试

| # | 技能 | 测试话术（说这个） | 期望激活 |
|---|------|------------------|---------|
| 1 | **Bug Hunting** | "支付接口偶发 500，帮我排查根因" | Bug Hunting |
| 2 | **Test Strategy** | "支付模块该怎么测，帮我设计测试策略" | Test Strategy |
| 3 | **Acceptance Testing** | "帮我用 BDD 写退款功能的验收测试" | Acceptance Testing |
| 4 | **Integration Testing** | "支付服务和订单服务之间的契约怎么测" | Integration Testing |
| 5 | **Edge Case Hunting** | "这个金额计算还有哪些边界没考虑到" | Edge Case Hunting |
| 6 | **Code Review Checklist** | "帮我 review 这个 PR，找高把握的问题" | Code Review Checklist |
| 7 | **Security Patterns** | "检查这段登录代码有没有 SQL 注入风险" | Security Patterns |

### 4 个组合技能的触发测试

| # | 组合技能 | 测试话术 | 期望激活 |
|---|---------|---------|---------|
| 8 | **Pre-Merge Quality** | "这个 PR 合并前帮我做质量门禁检查" | Pre-Merge Quality Pipeline |
| 9 | **Test Pipeline** | "帮我完整测试这个功能，端到端走一遍" | Test Pipeline |
| 10 | **Bug Resolution** | "这个 bug 帮我彻底修了，从定位到验证" | Bug Resolution Pipeline |
| 11 | **Feature Release** | "这个功能要上线了，帮我过完整发布流程" | Feature Release Pipeline |

> 验证要点：Claude 在响应中会提到它在用哪个技能（或调用 Skill 工具）。如果没自动触发，见下面排查。

---

## 五、排查问题

### 问题 1：技能没被发现

**症状**：`/context` 看不到技能，或 `ls .claude/skills/` 为空。

**排查**：
```bash
# 确认目录结构正确
find .claude/skills -name "SKILL.md" | head

# 每个 SKILL.md 必须在子目录里（不能直接放 .claude/skills/ 根）
# 正确：.claude/skills/bug-hunting/SKILL.md
# 错误：.claude/skills/SKILL.md
```

**修复**：确保每个技能是 `.claude/skills/<技能名>/SKILL.md` 结构。

### 问题 2：技能被发现但不自动触发

**症状**：技能在列表里，但说需求时不激活。

**排查**：检查 `description` 写法。
- ❌ 差：`description: 帮助处理 bug。`（模糊、非第三人称）
- ✅ 好：`description: This skill should be used when the user asks to "fix a bug", "debug an error"...`（第三人称 + 引号触发短语）

**修复**：编辑 SKILL.md，按"第三人称 + 具体触发短语"重写 description，然后热重载（见下）。

### 问题 3：技能改了不生效

**症状**：改了 SKILL.md，Claude 还用旧的。

**修复**（热重载）：
```
# 交互式会话里输入
/reload-skills
```
或退出重进会话。Claude Code 文件监控到变化会增量重载，但有时需手动触发。

### 问题 4：触发到错的技能

**症状**：说"修 bug"却激活了别的。

**排查**：多个技能的 description 触发短语重叠。
- `Bug Hunting`（单点修 bug）vs `Bug Resolution Pipeline`（端到端闭环）容易混淆。

**区分话术**：
- 只想定位：`"帮我排查这个 bug 的根因"` → Bug Hunting
- 要彻底修：`"帮我彻底修了这个 bug，从定位到验证"` → Bug Resolution Pipeline

### 问题 5：上下文预算超限警告

**症状**：启动时报"skill description truncated"。

**排查**：技能太多，description 总和超 2% 上下文。

**修复**：
- 删掉不用的技能
- 或在 SKILL.md frontmatter 加 `user-invocable-only: false`（仅菜单可见，不自动激活）
- 或精简 description

---

## 六、组合技能流水线测试

组合技能是核心价值——一个触发走完整条链。验证它们能正确串起多阶段。

### 测试 1：Pre-Merge Quality 流水线

```bash
cd claude-code
# 假设有改动（或用 git diff 模拟）
git diff HEAD~1 --stat

# 触发组合技能
claude -p "这个改动合并前帮我做质量门禁检查，走审查、边界、安全三步" \
  --allowedTools "Read,Grep,Glob,Bash(git diff:*)"
```

**期望**：Claude 依次执行
1. Stage 1 Code Review → 找 review findings
2. Stage 2 Edge Hunting → 找边界缺口
3. Stage 3 Security → 扫安全漏洞
4. 输出 Pre-Merge Quality Report + Go/No-Go 决策

### 测试 2：Bug Resolution 闭环

```bash
claude -p "支付扣款偶发重复，帮我彻底修了：定位根因、修复、审查修复、验证，全闭环" \
  --allowedTools "Read,Grep,Glob,Bash(npm test:*)"
```

**期望**：4 阶段闭环，置信度≥80 才修，修后审查+测试，上限 3 次迭代。

### 测试 3：Feature Release 全流程

```bash
claude -p "退款功能要上线，帮我过完整发布流程：审查、单元、验收、集成、边界、安全" \
  --allowedTools "Read,Grep,Glob,Bash(npm test:*),Bash(npm run coverage:*)"
```

**期望**：6 阶段全过，输出 SHIP/HOLD 决策。

---

## 七、日常使用建议

### 1. 项目根放 SKILLFORGE.md（项目上下文）

在项目根创建 `SKILLFORGE.md`（或 `CLAUDE.md`），告诉 Claude 这个项目用什么技能、什么规范：

```markdown
# 项目规范

## 技能使用
- PR 提交前必跑：Pre-Merge Quality Pipeline
- 新功能交付：Feature Release Pipeline
- bug 工单：Bug Resolution Pipeline

## 技术栈
- 语言：TypeScript / Python
- 测试：jest / pytest
- 覆盖率目标：行≥80%，分支≥70%
```

Claude 启动会自动读这个文件，技能+规范就位。

### 2. 团队共享（git 提交）

```bash
# 把项目级技能和规范提交
git add .claude/skills/ SKILLFORGE.md
git commit -m "chore: 共享 SkillForge 技能到团队"
git push
```

团队拉取后自动拥有相同技能库。

### 3. 定期更新技能

技能源在 `skillforge/skills/` 维护，更新后同步到 `.claude/skills/`：

```bash
# 方式 B（复制）用户执行
cp -rf skillforge/skills/* .claude/skills/

# 然后会话里热重载
/reload-skills
```

软链接用户无需此步（自动同步）。

---

## 八、跨平台补充（Cursor / Codex）

如果团队混用工具，技能方法论一致但接入方式不同：

### Cursor

把适配版规则放到 `.cursor/rules/`：

```bash
# 已在 skillforge/cross-platform/cursor/rules/qa-loop.mdc
mkdir -p .cursor/rules
cp skillforge/cross-platform/cursor/rules/qa-loop.mdc .cursor/rules/
```

Cursor 按 `globs` 匹配文件自动启用，或编辑代码时 AI 参考。

### Codex CLI

把 QA Loop section 合并进 `AGENTS.md`：

```bash
# 已在 skillforge/cross-platform/codex/AGENTS.md
# 把其中的 "Platform Agent: QA Loop" section 复制到项目根 AGENTS.md
cat skillforge/cross-platform/codex/AGENTS.md >> AGENTS.md
```

Codex 启动总加载，无需触发。

### 三家能力差异（关键）

| 能力 | Claude Code | Cursor | Codex |
|------|-------------|--------|-------|
| 真并行多 Agent | ✅ | ❌ 单 Agent | ❌ 单 Agent |
| 强制门禁 | ✅ | ⚠️ 提示约束 | ⚠️ 提示约束 |
| 自动语义触发 | ✅ | ⚠️ globs | ⚠️ 总加载 |

> 详见 [cross-platform/PLATFORM-AGENT-GUIDE.md](cross-platform/PLATFORM-AGENT-GUIDE.md)

---

## 附录：技能触发短语速查表

| 技能 | 关键触发短语 |
|------|-------------|
| Bug Hunting | fix a bug / debug / trace a crash / root cause / null pointer / race condition |
| Test Strategy | write tests / add coverage / how to test / test strategy / what tests |
| Acceptance Testing | acceptance tests / business requirements / BDD / Gherkin / user story |
| Integration Testing | integration tests / contract testing / mock strategy / multi-service |
| Edge Case Hunting | edge cases / boundary / what could go wrong / missing scenarios |
| Code Review Checklist | review my code / check this PR / find issues / code review |
| Security Patterns | security / vulnerabilities / injection / XSS / is this safe |
| **Pre-Merge Quality** | review before merge / pre-merge check / quality gate / ready to merge |
| **Test Pipeline** | full tests / complete testing / test pipeline / test end-to-end |
| **Bug Resolution** | fix completely / root cause and fix / end-to-end bug fix |
| **Feature Release** | release feature / ship / go-live checklist / pre-release checks |

---

## 快速验证清单（一次性走完）

```bash
# 1. 启用
cd claude-code
mkdir -p .claude/skills && cp -r skillforge/skills/* .claude/skills/

# 2. 验证发现
find .claude/skills -name "SKILL.md" | wc -l   # 预期 11

# 3. 启动会话
claude

# 4. 会话内自检
#    输入: /context        → 看技能 listing
#    输入: /reload-skills → 确认可热重载

# 5. 触发测试（挑一个）
#    输入: "支付接口偶发500，帮我排查根因" → 应激活 Bug Hunting
```

---

*启用后，团队从"手动逐个调用能力"升级到"说需求自动按流程走"。原子技能精准单点，组合技能自动流水线，二者互补。*

> 相关文档：
> - [USAGE-GUIDE.md](USAGE-GUIDE.md) — 框架整体使用
> - [COMPOSITE-SKILLS-GUIDE.md](COMPOSITE-SKILLS-GUIDE.md) — 组合技能详解
> - [CAPABILITIES-MAPPING.md](CAPABILITIES-MAPPING.md) — 能力溯源
