# Agent 方法论增强说明（Skills Infusion）

> loop-engine 的 4 个核心 agent，注入了 skillforge skills 里 6 个方法论 skill 的**精华**，让 agent 更专业。
>
> 本文说明：每个注入的**作用、原理、运行机制、使用方式**，便于团队理解、溯源、维护。
>
> 与 [AGENTS-GUIDE.md](AGENTS-GUIDE.md)（agent 职责/配置）互补——本文专讲"方法论增强"。

---

## 一、概述：什么是方法论注入

loop 的每个 agent 是一次结构化 LLM 调用，其"专业度"由 `.md` 的 system_prompt 决定。原始 `.md` 是精简的角色定义。

**方法论注入** = 把 skillforge skills 里验证过的**方法论精华**（对抗验证、根因分析、置信度校准、边界清单、依赖策略、安全模式）摘进对应 agent 的 `.md`，让 agent 的 system_prompt 自带"怎么做才专业"的知识。

### 注入对照总表

| loop agent | 注入来源 skill | 增强的能力 | 原理 |
|-----------|---------------|-----------|------|
| **code-reviewer** | code-review-checklist + security-patterns | 对抗验证过滤假阳性、覆盖 9 类安全模式 | 多视角对抗 + 模式预筛 |
| **bug-fixer** | bug-hunting | 根因五步法、修根因不修症状的模式映射 | 根因 > 症状，防复发 |
| **test-data-preparer** | edge-case-hunting + integration-testing | 边界清单、依赖策略决策、契约测试 | 穷尽边界 + 避免过度 mock |
| **confidence-evaluator** | bug-hunting | 低置信反模式（何时必给低分） | 反例驱动校准 |

> **只注入方法论类**。编排类 skill（bug-resolution/feature-release/pre-merge/test-pipeline）与 loop 编排重叠，**不注入**（避免重复造轮子）。

---

## 二、逐个增强详解

### 1. code-reviewer ← code-review-checklist + security-patterns

**注入内容**：
- **对抗验证**（from code-review-checklist）：报每个发现前先尝试推翻它——是否真失败？是预存问题？仅凭 diff 能复现？推翻不掉才报
- **置信度门槛 ≥80**：0-100 评分，只有 ≥80 才报（高信号优先于数量）
- **9 类安全模式**（from security-patterns）：注入 SQL/命令/LDAP 注入、XSS、eval、不安全反序列化、硬编码密钥、路径穿越、弱加密、禁用 TLS

**作用**：审查更准更全
- 对抗验证 → 过滤假阳性（review 不被噪音淹没）
- 置信度门槛 → 只报高把握问题（不浪费 fixer 时间）
- 9 安全模式 → security 视角有具体扫描清单（非泛泛"看看安全"）

**原理**：
- **对抗验证**：LLM 默认"乐于报问题"，但假阳性侵蚀信任。强制"先推翻再报"，把报告门槛从"看起来像"提到"推翻不掉"
- **置信度量化**：把模糊的"我觉得有问题"变成 0-100 的可判断信号，80 是经验阈值
- **模式预筛**：安全漏洞有典型形态（字符串拼接查询、`innerHTML`），给具体清单比让模型"自己想"更可靠

**运行机制**：见第三章。

---

### 2. bug-fixer ← bug-hunting

**注入内容**：
- **根因五步法**：Reproduce（确认真触发）→ Trace（反向追调用链+数据流）→ Root cause（什么不变量被破坏）→ Fix minimal（根因+所有触发）→ Verify（确认关闭所有错误路径）
- **5 大 bug 模式的根因映射**：
  - null/NPE → 找 null 从哪产生，而非加 `!=null`
  - 竞态（check-then-act）→ 加原子性，而非重试
  - 逻辑错误 → 修边界/比较，而非 catch 错误情况
  - 错误吞掉（空/宽 catch）→ 精确处理或传播，而非加宽 catch
  - 状态漂移 → 让更新原子化，而非下游补丁

**作用**：修根因不修症状，防复发
- 五步法 → 强制走根因路径（而非看到报错就打补丁）
- 模式映射 → 每类 bug 给出"该修哪、不该修哪"

**原理**：
- **根因 > 症状**：症状补丁修了表象，根因还在，换个路径又崩（"修了又犯"的根源）
- **不变量视角**：bug 本质是某个不变量被破坏，修复 = 恢复不变量，而非绕过它
- **所有触发**：一个根因可能有多个触发路径，只修报告的那条，其他路径仍会崩

---

### 3. test-data-preparer ← edge-case-hunting + integration-testing

**注入内容**：
- **边界清单**（from edge-case-hunting）：0/空/null · min/max/off-by-one · 负数 · 溢出 · unicode/emoji/零宽 · 超大输入(DoS)；状态转换边界（并发修改/中断部分态）；环境边界（时序/时区/网络丢包）
- **依赖策略决策表**（from integration-testing）：每个依赖类型选合适策略——自有 DB 用 real(testcontainers)、外部 API 用 mock/replay、MQ 用 real、时钟用注入
- **契约测试（CDC）**：生产者改 schema → 消费者崩；记录消费者期望，CI 验证

**作用**：测试数据更全，防"测过但生产崩"
- 边界清单 → 数据覆盖极端值（上线后事故的最大来源）
- 依赖策略 → 避免过度 mock（mock 通过但生产崩是集成测试头号杀手）
- 契约测试 → 防跨服务破坏性变更

**原理**：
- **穷尽边界**：极端输入是 bug 重灾区，靠灵光一闪会漏，用清单系统覆盖
- **避免过度 mock**：mock 隔离了真实行为，越 mock 越偏离生产；自有依赖优先 real（抓 mock 看不到的 schema/事务/序列化问题）
- **契约即校验**：跨服务兼容性不能等生产才发现，消费者记录期望、提供者 CI 校验，破坏性变更部署前就失败

---

### 4. confidence-evaluator ← bug-hunting

**注入内容**：
- **低置信反模式清单**——明确哪些情况**必给低分（≤0.4，必须 fail gate）**：
  - 症状补丁（加 `!=null` 而非修 null 来源）
  - 无测试覆盖修复路径 / 测试被 `@skip` 让它过
  - 加宽 `catch Exception` / 吞错误让 finding 消失
  - 删/禁失败代码而非修复
  - 只修一个触发，其他路径仍在
- 补充 ≤0.7 / ≥0.9 的校准区间

**作用**：评估更准、更敏锐
- 反模式 → 给出"绝对不能算高置信"的硬信号（而非靠感觉打分）
- 校准 → 让"通过 gate"有客观标准（根因+测试+无回归+checklist 全过才 ≥0.9）

**原理**：
- **反例驱动**：比正向列举"什么算好"，反例更锐利——"只要命中这些，就是低分"
- **防止橡皮图章**：confidence-evaluator 易流于"看起来修了就给高分"，反模式强制它在症状补丁/无测试/吞错误时必须给低分让 gate fail

---

## 三、运行机制：注入如何生效

### 注入的物理形式
方法论精华**直接写进了 agent 的 `.md` 文件**（system_prompt 正文），每段标注 `(from <skill>)` 便于溯源。

### 生效路径（每次真实调用）
```
QALoop._invoke_agent("code-reviewer", prompt)
  └─ Agent.run(prompt)
       └─ chain.call(prompt, system_prompt=<整个 code-reviewer.md 的 body>)
                                   ↑
                       方法论精华就在这里 (对抗验证/置信度/9安全模式)
                                   ↓
            LLM 每次调用都"看到"这些方法论 → 按它审查
```

**关键点**：方法论是 **system_prompt 的一部分**，每次 agent 调用自动携带，LLM 在生成 Finding/修复/置信度时遵循这些方法论。**无需运行时加载、无需 Skill 工具、无需 Claude Code**。

### 与 Skill 渐进加载的区别（诚实讲）
- skillforge/Claude Code 的 SkillLoader 是**运行时按需加载**（元数据常驻、body 激活时加载、references 按需 Read）
- **loop 不能用这种方式**：loop 的 agent 通过 SDK 调 LLM（非 Claude Code 运行时），没有 Skill 工具，无法运行时触发加载
- 所以 loop 采用**静态注入**：方法论直接进 system_prompt，每次调用都带——简单、可靠、零运行时依赖

### 为什么精简（不整段拷贝）
system_prompt 每次调用都消耗 token。整段拷贝会让每次审查调用多花几千 token。所以注入的是**精华**（模式名 + 一句话要点），而非整个 skill 文档。规模控制：每个 agent 增幅 ~1-2K 字节，可忽略。

---

## 四、使用方式

### 1. 默认就生效（无需配置）
注入已写进 `agents/*.md`。loop 真实运行（`--no-dry-run`）时，每次 agent 调用自动携带这些方法论。**开箱即用，零配置**。

### 2. 溯源（这段方法论哪来的）
每个注入段都有 `(from <skill>)` 标记。如需查完整原文：
```bash
# 查 code-reviewer 注入的 code-review-checklist 完整方法论
cat ../skillforge/skills/code-review-checklist/references/review-patterns.md
# 查 security-patterns 的 25 漏洞类
cat ../skillforge/skills/security-patterns/references/vulnerability-classes.md
```

### 3. 调整（想让某 agent 更强/更简）
直接编辑 `agents/<name>.md` 对应段——加/删模式、改置信度阈值、补充项目特定规则。改了立即生效（下次 agent 调用就用新 prompt）。

### 4. 项目特定补充
在 agent `.md` 末尾加项目规则（如"本项目禁止用 eval"），和方法论一起作为 system_prompt。

### 5. 验证注入效果
```bash
# 看注入后各 agent 的方法论段
grep -A3 "from " agents/code-reviewer.md
# 看规模 (应精简)
wc -l agents/*.md
```

---

## 五、维护指南

### 注入来源 → 完整 skill 映射
| agent.md 段 | 完整 skill 位置 |
|------------|----------------|
| code-reviewer 的对抗验证/置信度 | `skillforge/skills/code-review-checklist/` |
| code-reviewer 的 9 安全模式 | `skillforge/skills/security-patterns/` |
| bug-fixer 的根因五步法 | `skillforge/skills/bug-hunting/` |
| test-data-preparer 的边界清单 | `skillforge/skills/edge-case-hunting/` |
| test-data-preparer 的依赖策略 | `skillforge/skills/integration-testing/` |
| confidence-evaluator 的低置信反模式 | `skillforge/skills/bug-hunting/` |

### 更新流程
当 skill 方法论升级时：
1. 看 skill 完整版（上表位置）
2. 摘取新精华（保持精简）
3. 更新对应 agent.md 的注入段（保留 `from <skill>` 标记）
4. 不需改引擎代码

---

## 六、与其他协同的关系（全栈增强）

loop-engine 现在具备三层增强，互补不冲突：

| 层 | 增强 | 来源 |
|----|------|------|
| **引擎层** | 真并行 + budget + structuredOutput | 协同① WorkflowEngine |
| **事件层** | PostToolUse 审查 + Stop hook 强制继续 | 协同② HookSystem |
| **知识层** | 6 方法论注入 4 agent | 本文（Skills Infusion） |

三层叠加：更强的编排 + 事件驱动 + 更专业的 agent 知识。全部**不破坏独立部署**（skillforge 不可见时引擎/事件层静默回退，知识层已静态注入恒生效）。

---

## 附：注入后的 agent 规模（验证精简）

| agent | 注入前 | 注入后 | 增幅 |
|-------|--------|--------|------|
| code-reviewer | 33 行 / 1.4K | 44 行 / 2.6K | +1.2K |
| bug-fixer | 34 行 / 1.1K | 48 行 / 2.1K | +1.0K |
| test-data-preparer | 87 行 / 5.1K | 103 行 / 6.3K | +1.2K |
| confidence-evaluator | 58 行 / 2.5K | 68 行 / 3.2K | +0.7K |

每次调用的额外 token 开销：可忽略（1-2K 字节 ≈ 几百 token，相对审查/修复的价值微不足道）。

---

*6 个方法论 skill 的精华 → 4 个核心 agent → 每次调用自动携带 → 审查更准、修复更稳、测试更全、评估更敏锐。静态注入、零运行时依赖、可溯源维护。*
