# Claude Code 如何使用技能 — 机制原理详解

> Claude Code 用技能的方式跟普通"配置文件"很不一样——它靠**渐进式加载 + 语义自动激活**。本文用 SkillForge 创建的技能举例，讲清楚全流程。

---

## 一、Claude Code 用技能的完整生命周期

Claude Code 处理一个技能，经历 6 个阶段：

```
① 发现    ② 元数据常驻   ③ 语义匹配   ④ 激活加载   ⑤ 按需深挖   ⑥ 热重载
扫描目录 → 系统提示里   → 用户说话   → 读SKILL.md → Read引用 → 改了立即生效
         放name+desc    自动判断     的body       /跑script
```

### ① 发现：扫描含 SKILL.md 的目录

Claude Code 启动时扫描这几个目录，找所有含 `SKILL.md` 的子目录：
- `.claude/skills/`（项目级，团队共享）
- `~/.claude/skills/`（用户级，所有项目）
- 插件的 `skills/` 目录

SkillForge 创建的技能放在 `skillforge/skills/` 下，每个子目录（如 `bug-hunting/SKILL.md`）会被发现。验证时已确认 11 个技能（7 原子 + 4 组合）全部被发现。

### ② 元数据常驻：只有 name + description 进系统提示

关键设计：**不是整个 SKILL.md 都加载**。只有 frontmatter 的 `name` 和 `description`（约 100 字/技能）始终在上下文里。11 个技能总共才 ~1.1k 字，**不拖慢 Agent**。

所以 `description` 的写法至关重要——它就是"触发器"。SkillForge 的写法：

```yaml
description: This skill should be used when the user asks to "fix a bug", "debug an error", "trace a crash"...
```

带引号的具体触发短语，让 Claude 能语义匹配。

### ③ 语义匹配：Claude 自己判断该不该用（无独立分类器）

Claude Code **不另设分类器模型**。是 Claude 本身看用户消息 + 系统提示里所有技能的 description，**用自己的语言理解判断**哪个相关。

三种触发方式：

| 触发 | 含义 | 例子 |
|------|------|------|
| `user-slash` | 用户显式输入 `/技能名` | `/bug-hunting` |
| `claude-proactive` | Claude 自主判断相关并调用 | 用户说"这里为啥报空指针"→ 自动激活 bug-hunting |
| `nested-skill` | 一个技能引用另一个 | pre-merge-quality 内部引用 Code Review |

### ④ 激活加载：匹配后才读 SKILL.md 的 body

匹配到后，Claude 调用 **Skill 工具**，加载那个 SKILL.md 的正文（Tier 2，<2k 字）。这步才消耗 Token——平时是 0。

例如用户说"上线前审查一下"，匹配到 `Pre-Merge Quality Pipeline`，才加载它的 3 阶段流程（审查→边界→安全）。

### ⑤ 按需深挖：references 和 scripts 惰性加载

SKILL.md body 里只是**指针**：

```markdown
For the full 30+ pattern catalog, consult references/bug-patterns.md
For automated tracing, use scripts/trace-error.sh
```

- `references/bug-patterns.md` —— Claude **用 Read 工具**按需读取（Tier 3）。只在真正需要那 30 个 bug 模式时才进上下文。
- `scripts/trace-error.sh` —— Claude **用 Bash 工具执行**，**源码不进上下文**，只取输出。这是省 Token 的关键。

### ⑥ 热重载：改了立即生效

改了 SKILL.md，不用重启——文件系统监控到变化，**只重新通告那个技能的 delta**（不全量重载，每次省 ~600 Token）。

---

## 二、用一个真实例子串起来

假设用户说："支付接口偶发 500，帮我彻底修了"

Claude Code 内部流程：

1. **语义匹配**：扫描系统提示里 11 个技能的 description
   - `Bug Resolution Pipeline` 的 description 含 "fix this bug completely"、"root cause and fix"、"end-to-end bug fix"
   - "彻底修了"语义命中 → 选中它

2. **激活加载**：加载 Bug Resolution 的 body（4 阶段：定位→修复→审查→验证）

3. **执行 Stage 1**：body 指引调用 `Bug Hunting` 原子技能 → 加载它的方法论

4. **按需深挖**：修 bug 时 Read `bug-patterns.md`（找竞态条件模式）；跑 `trace-error.sh`（追踪错误）

5. **门禁流转**：定位置信度≥80 → 修复 → 审查修复 → 测试验证。任一失败回退，上限 3 次

---

## 三、技能在系统提示里实际长什么样

Claude Code 启动后，系统提示里有一段（对用户不可见）：

```
The following skills are available:
- Bug Hunting: This skill should be used when the user asks to "fix a bug"...
- Test Strategy: This skill should be used when the user asks to "write tests"...
- Pre-Merge Quality Pipeline: This skill should be used when the user asks to "review before merge"...
... (11 个，每个约 100 字)
```

Claude 看用户消息 + 这段，决定调不调用、调哪个。这就是 description 写法决定触发准确性的原因。

---

## 四、三种调用方式（实际怎么用）

### 方式 1：自然语言（最常用，自动激活）

```
你："帮我把这个功能发布前的质量过一遍"
→ Claude 自动激活 Feature Release Pipeline
→ 走完审查→单元→验收→集成→边界→安全 6 阶段
```

### 方式 2：斜杠命令（显式）

```
你：/bug-resolution
（如果配了对应的 /命令）
```

### 方式 3：组合技能内部引用原子技能（nested）

```
pre-merge-quality 激活后，body 指引：
  Stage 1 → 调用 Code Review Checklist
  Stage 2 → 调用 Edge Case Hunting
  Stage 3 → 调用 Security Patterns
→ 自动串成流水线，你只触发一次
```

---

## 五、在当前项目实际启用（Claude Code）

SkillForge 的技能在 `skillforge/skills/`，但 Claude Code 默认扫 `.claude/skills/`。启用方法：

### 方式 A：软链接（推荐，保持单一真相源）

```bash
cd claude-code
ln -s skillforge/skills .claude/skills
```

### 方式 B：直接复制

```bash
cp -r skillforge/skills/* .claude/skills/
```

启用后验证：
- 在 Claude Code 里输入 `/` 看技能列表
- 说"帮我查下安全风险"→ 看是否激活 Security Patterns
- 说"上线前检查"→ 看是否激活 Pre-Merge Quality

---

## 六、关键机制总结

| 机制 | 作用 | 为什么这样设计 |
|------|------|---------------|
| 只常驻 name+description | 省 Token | 上下文是稀缺资源 |
| 语义匹配（无分类器） | 自动触发 | 用 LLM 自身理解，零额外成本 |
| 三级加载 | 按需付费 | 平时不占，用时才读 |
| scripts 不进上下文 | 极致省 Token | 只取执行输出 |
| 热重载 delta | 改即生效 | 不重启、不全量重载 |
| description 带触发短语 | 触发准确 | 具体短语比模糊描述命中率高 |

**一句话**：Claude Code 不是"加载技能配置"，而是**把技能 description 当成它自己的能力清单常驻，靠语义判断何时该用哪个，用时才付费加载细节**。这就是为什么装 11 个技能也不会拖慢它，而你说"上线前检查"它能自动串起 6 个阶段的流水线。

---

## 附：技能机制的工程价值

这套机制解决了 LLM Agent 的三个核心矛盾：

| 矛盾 | 解决机制 |
|------|---------|
| 能力多 vs 上下文有限 | 渐进式加载（元数据常驻，详情按需） |
| 自动触发 vs 准确性 | 语义匹配（description 触发短语） |
| 可演进 vs 不中断 | 热重载（delta 增量更新） |

对团队的意义：
- **可持续积累**：技能库能无限增长而不拖慢 Agent（元数据总共才 ~1k 字）
- **零配置触发**：说需求即可，不用记技能名
- **低维护成本**：改了立即生效，不重启

> 相关文档：
> - [ENABLEMENT-GUIDE.md](ENABLEMENT-GUIDE.md) — 启用与验证操作步骤
> - [CAPABILITIES-MAPPING.md](CAPABILITIES-MAPPING.md) — 能力溯源
> - [COMPOSITE-SKILLS-GUIDE.md](COMPOSITE-SKILLS-GUIDE.md) — 组合技能
