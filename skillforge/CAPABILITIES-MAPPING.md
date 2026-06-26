# SkillForge 能力溯源与团队使用指南

> 详细说明 7 个技能 + 4 个平台 Agent **各自采用了 Claude Code 的哪些能力、原理机制、优势、作用，以及解决了什么具体问题**。
>
> 面向团队：读完即可理解每个能力背后的机制，知道何时用、怎么用、为什么有效。

---

## 总览：能力映射矩阵

### 7 个技能 → Claude Code 能力溯源

| 技能 | 主要采用的 Claude Code 能力 | 核心机制 |
|------|----------------------------|---------|
| **Bug Hunting** | 渐进式技能加载 + asyncRewake 思想 | 30+ 模式库按需加载；根因置信度评分防误修 |
| **Test Strategy** | 渐进式技能加载 + Workflow pipeline 思想 | P0-P3 优先级；覆盖率目标量化 |
| **Acceptance Testing** | Markdown 配置哲学 + 上下文窗口约束 | BDD/Gherkin 业务语言；活规范 |
| **Integration Testing** | 渐进式技能加载 + Git-First 隔离 | 依赖策略决策；契约测试防破坏性变更 |
| **Edge Case Hunting** | 对抗式验证思想 + 上下文预算管理 | 5 类边界 checklist；loop-until-dry |
| **Code Review Checklist** | Workflow 对抗验证 + 置信度过滤 | 5 质量模式；≥80 才报防假阳性 |
| **Security Patterns** | asyncRewake 持续审查 + Tool(param:value) | 9 模式预筛；25+ OWASP 漏洞类 |

### 4 个平台 Agent → Claude Code 能力溯源

| Agent | 主要采用的 Claude Code 能力 | 核心机制 |
|-------|----------------------------|---------|
| **qa-orchestrator** | Workflow DSL + Agent Loop + Stop Hook | loop 编排；门禁决策；收敛检测 |
| **code-reviewer** | Markdown Agent 定义 + Workflow 对抗验证 | 只读工具；置信度≥80；结构化输出 |
| **bug-fixer** | Git-First 隔离 + Bug Hunting 根因 | 最小权限工具；根因修复 |
| **test-runner** | Tool(param:value) + 渐进式加载 | 真实执行测试；不靠 LLM 编造 |

---

## 第一部分：7 个技能的能力溯源详解

---

### 1. Bug Hunting（bug 狩猎）

**采用的 Claude Code 能力**：
- 🔹 **渐进式技能加载**（三级：元数据→方法论→模式库）
- 🔹 **asyncRewake 的持续审查思想**（修复后异步验证根因是否真消除）
- 🔹 **Compaction 的置信度思想**（防误判，只在高置信时动手）

**原理与机制**：
- 三级加载：30+ bug 模式库放在 `references/`（Tier 3），**默认不占 Token**，只有真正修 bug 时才 Read 进上下文。元数据（~100 字）始终可见，保证「修 bug」时能触发。
- 五步法 `reproduce → trace → root-cause → fix → verify` 把人类的直觉调试**结构化**，强制走「根因」而非「症状」。
- 置信度评分 0-100 是 asyncRewake 安全审查的精华：只有 ≥80 的强证据才动手修，避免凭猜测乱改引入新 bug。

**优势**：
- 根治「只修症状不修根因」（bug 修了又犯的根因）
- 30+ 模式库是**可对照的清单**，不是泛泛「注意质量」
- 置信度门槛降低误判风险

**作用**：
- bug 定位（反向追踪调用链）
- 根因分析（找破坏的不变量）
- 修复决策（何时该修、怎么修最小）

**解决的问题**：
- 同一类 bug 反复出现（一直在修症状）
- 偶发性难复现 bug（需要系统 trace）
- 修复后又引入新 bug（缺乏验证闭环）

---

### 2. Test Strategy（测试策略）

**采用的 Claude Code 能力**：
- 🔹 **渐进式技能加载**（覆盖率策略按需加载）
- 🔹 **Workflow pipeline 的阶段化思想**（目标分析→类别选择→优先级→覆盖率）
- 🔹 **上下文窗口是一等约束**（不追 100%，把钱花在刀刃上）

**原理与机制**：
- 先规划再写：把「想到哪测到哪」变成**有策略的覆盖**。
- P0-P3 优先级矩阵：P0 关键路径必须 100%，P1≥80%——这是 Token 预算管理思想在测试上的映射（不平均用力）。
- 「不追 100%」直接借鉴 Compaction 的「最后 10-20% 成本指数级上升」哲学。

**优势**：
- 覆盖无缺口（先有策略矩阵）
- 成本可控（按优先级投入）
- 明确的量化目标（行≥80%、分支≥70%）

**作用**：
- 新模块测试方案设计
- 补覆盖率（按 P0→P3 顺序）
- TDD 开发的策略先行

**解决的问题**：
- 覆盖率低不知从哪补
- 测试写得没章法、有缺口
- 关键路径没重点测

---

### 3. Acceptance Testing（功能/验收测试）

**采用的 Claude Code 能力**：
- 🔹 **Markdown-as-Configuration 哲学**（Gherkin `.feature` 是可读的活规范）
- 🔹 **上下文窗口约束**（业务语言而非代码黑话，聚焦需求）
- 🔹 **Convention-over-Config**（BDD 框架按文件位置自动发现）

**原理与机制**：
- 业务驱动而非实现驱动：回答「是否满足业务需求」而非「函数能否跑通」。
- BDD/Gherkin 的 Given-When-Then 是**自然语言规范**，既是测试也是文档（活规范）。
- Example Mapping（故事+规则+例子+问题）在写 Gherkin 前与业务方对齐——这是「渐进式加载」的协作版（先轻量对齐再细化）。

**优势**：
- 测试即文档（活规范，通过即需求满足）
- 业务方可读（非代码黑话）
- 防止「测了实现却没测需求」

**作用**：
- 验收标准定义
- 用户故事拆解测试
- 与产品/业务方对齐

**解决的问题**：
- 测了代码却没满足业务需求
- 验收标准模糊（"能跑就行"）
- 开发和业务理解不一致

---

### 4. Integration Testing（集成测试）

**采用的 Claude Code 能力**：
- 🔹 **渐进式技能加载**（依赖策略表按需加载）
- 🔹 **Git-First 隔离**（testcontainers 真实环境隔离）
- 🔹 **Convention-over-Config**（契约测试自动验证破坏性变更）

**原理与机制**：
- 依赖策略决策表（real/mock/fake/replay）是核心：**「过度 mock」是测试通过但生产崩的头号杀手**——借鉴 Git-First「用真实基础设施而非自建」哲学，优先用真实依赖。
- 契约测试（Consumer-Driven Contract）：消费者记录期望→提供者 CI 验证→破坏性变更**部署前就失败**。这是 Convention-over-Config 的跨服务版（约定即校验）。
- 测试边界从窄到宽（narrow→broad）：借鉴 Workflow pipeline 的阶段递进。

**优势**：
- 抓住 mock 抓不到的集成 bug（schema/事务/接线）
- 契约测试防跨服务破坏性变更
- flaky test 系统性防护

**作用**：
- 服务间交互测试
- API 契约/兼容性验证
- 多服务数据流验证

**解决的问题**：
- mock 过度导致生产崩
- 服务 B 改 API，A 生产才崩
- 集成测试 flaky（时序/共享状态）

---

### 5. Edge Case Hunting（边界猎杀）

**采用的 Claude Code 能力**：
- 🔹 **Workflow 的对抗式验证 + loop-until-dry 思想**（穷尽式找遗漏）
- 🔹 **上下文预算管理**（checklist 按需 Read，不全量加载）
- 🔹 **多样性视角**（5 类边界覆盖不同失败模式）

**原理与机制**：
- 5 类边界（数值/状态/环境/隐藏假设/横切）是**对抗式验证的多镜头**——单一视角会漏，多类覆盖才能穷尽。
- 完整 checklist 借鉴 loop-until-dry：持续勾选直到无遗漏，而非一次性扫一眼。
- 「隐藏假设」是最有价值的一类——它捕捉的是 LLM 和人都易忽略的**心智模型缺口**。

**优势**：
- 系统性（不靠灵光一闪）
- 多维度（5 类覆盖不同失败）
- 可勾选 checklist（防遗漏）

**作用**：
- 上线前最后一道检查
- 测试查漏补缺
- 敏感逻辑（金钱/并发/外部依赖）加固

**解决的问题**：
- 漏测边界导致生产事故
- 「没想到还有这种情况」
- 压测前场景不全

---

### 6. Code Review Checklist（代码审查）

**采用的 Claude Code 能力**：
- 🔹 **Workflow DSL 的 5 个质量模式**（对抗验证/多样视角/评委团/loop-until-dry/完整性批评）
- 🔹 **置信度过滤**（≥80 才报，借鉴 asyncRewake 安全审查）
- 🔹 **渐进式加载**（review 模式库按需 Read）

**原理与机制**：
- 5 质量模式直接来自 Workflow DSL 的对抗验证体系：
  - **对抗式验证**：派怀疑者试图推翻每个发现——过滤假阳性的核心机制
  - **多样性视角**：正确性/安全/性能/可复现 4 镜头，冗余审查抓不到的失败模式
  - **评委团**：多方案评分合成——架构决策用
  - **loop-until-dry**：持续审查直到 K 轮无新发现——穷尽式
  - **完整性批评**：最后问"还漏了什么"
- 置信度 ≥80 才报是 asyncRewake 安全审查的精华：**假阳性侵蚀信任**，宁可少报不可误报。

**优势**：
- 高信号（过滤假阳性，review 者不浪费时间）
- 多维度（5 模式覆盖不同审查角度）
- 可量化（置信度评分）

**作用**：
- PR review
- 提交前自审
- 关键改动深度审查

**解决的问题**：
- review 流于形式（只能挑语法）
- 假阳性多（一堆没用的意见）
- 漏真问题（单一视角盲区）

---

### 7. Security Patterns（安全审查）

**采用的 Claude Code 能力**：
- 🔹 **asyncRewake 持续审查机制**（每次改动自动扫描 9 模式）
- 🔹 **Tool(param:value) 权限思想**（危险操作识别与拦截）
- 🔹 **渐进式加载**（25+ 漏洞类按需 Read）

**原理与机制**：
- 9 模式预筛直接来自 security-guidance 插件的 PostToolUse Hook：**编辑代码时正则/子串快速扫描**，这是 asyncRewake 的同步预筛层。
- 25+ OWASP 漏洞类是 asyncRewake 的 LLM 深度审查层（异步、按需）。
- 危险命令黑名单（`rm -rf /`、`mkfs`）直接映射 Tool(param:value) 的危险路径拦截。

**优势**：
- 快速预筛（9 模式正则，毫秒级）
- 深度审查（25+ 漏洞类）
- OWASP 标准对齐
- 严重度分级

**作用**：
- 处理用户输入的安全审查
- 认证/支付逻辑审查
- 上线前安全审计

**解决的问题**：
- 注入/XSS/反序列化等漏洞
- 危险命令误执行
- 上线前安全检查遗漏

---

## 第二部分：4 个平台 Agent 的能力溯源详解

---

### 1. qa-orchestrator（编排者）

**采用的 Claude Code 能力**：
- 🔹 **Workflow DSL**（loop 编排：agent/parallel/pipeline/phase）
- 🔹 **Agent Loop + Stop Hook**（门禁决策：不达标强制继续）
- 🔹 **Markdown Agent 定义**（声明式 Agent，model=opus 深度决策）
- 🔹 **Convention-over-Config**（放 agents/ 自动发现）

**原理与机制**：
- Loop 编排是 Workflow DSL + Stop Hook 的融合：**Stop Hook 的 `decision: "block"` 机制**——门禁不通过就强制继续（注入 reason 为新 prompt），这是把简单循环变成「自动收敛引擎」的关键。
- max_iterations 防失控借鉴 Stop Hook 的 `MAX_STOP_HOOK_FIRINGS=3` 和运行时 `BLOCK_CAP=8`：**绝不无限循环**。
- 收敛检测 + 升级：不收敛时 AskUserQuestion 升级给人类决策——这是 asyncRewake 超限时的优雅降级。

**优势**：
- 自动收敛（不靠人盯）
- 防失控（硬上限）
- 可审计（每轮结构化记录）

**作用**：
- 平台级质量闭环
- CI/CD 自动化质量门
- 多 Agent 协调

**解决的问题**：
- 审查/修复/测试各做各的，无闭环
- 质量靠人肉盯，不可重复
- 无法在 CI 中自动化

---

### 2. code-reviewer（审查者）

**采用的 Claude Code 能力**：
- 🔹 **Markdown Agent 定义**（只读工具集：Grep/Read/git diff，最小权限）
- 🔹 **Workflow 对抗验证**（置信度≥80 才报）
- 🔹 **Tool(param:value) 最小权限**（tools 字段限制为只读，无法改代码）
- 🔹 **StructuredOutput**（结构化 findings 输出，供 bug-fixer 消费）

**原理与机制**：
- 只读工具集是「最小权限原则」的直接体现：reviewer **不能改代码**（无 Edit/Write），只能看——防止审查时顺手改坏。
- 置信度≥80 才报过滤假阳性：借鉴 Code Review Checklist 的核心。
- 结构化 findings JSON 输出是 Workflow Agent 间通信的标准模式。

**优势**：
- 安全（只读，不会破坏代码）
- 高信号（过滤假阳性）
- 可消费（结构化输出给 fixer）

**作用**：
- 扫描变更找问题
- 多维度审查（正确性/安全/质量/测试）
- 输出可执行 findings

**解决的问题**：
- 审查破坏代码（有写权限）
- 假阳性淹没真问题
- 审查结果无法传递给修复

---

### 3. bug-fixer（修复者）

**采用的 Claude Code 能力**：
- 🔹 **Git-First 隔离**（isolation: worktree，修复不影响主分支）
- 🔹 **Bug Hunting 根因分析**（修根因不修症状）
- 🔹 **Markdown Agent 定义 + 最小权限**（有 Edit/Write 但限定测试命令）
- 🔹 **Tool(param:value)**（`Bash(git diff:*)`、`Bash(npm test:*)` 参数级限制）

**原理与机制**：
- 根因修复是 Bug Hunting 的五步法落地：**理解根因→最小修复→自验证**。
- 工具限定为 `Bash(git diff:*)`、`Bash(npm test:*)` 等——Tool(param:value) 参数级权限，**只能跑安全的测试/查看命令**，不能跑 `rm` 或 `push`。
- 限定 scope（只修报告的 issue，不扩展重构）防 scope creep。

**优势**：
- 根治（修根因）
- 安全（参数级工具限制）
- 精准（最小修复，不扩展）

**作用**：
- 接收 findings 逐个修
- 根因分析
- 自验证修复

**解决的问题**：
- 修症状不修根因
- 修复时越权操作（删/推代码）
- scope 蔓延（顺手重构）

---

### 4. test-runner（测试者）

**采用的 Claude Code 能力**：
- 🔹 **Tool(param:value)**（`Bash(npm test:*)`、`Bash(pytest:*)` 参数级限定测试命令）
- 🔹 **渐进式加载**（覆盖率策略按需参考）
- 🔹 **Convention-over-Config**（自动检测项目类型选测试命令）

**原理与机制**：
- 真实执行测试（subprocess）而非 LLM 编造——这是最关键的诚实设计：**测试结果必须真实，不能让 AI 编「10/10 通过」**。
- Tool(param:value) 把 Bash 限定为测试相关命令（`npm test`/`pytest`/`jest`/`go test`），不能跑别的。
- 自动检测项目类型（看 package.json/pom.xml/go.mod）选命令——Convention-over-Config。

**优势**：
- 真实（不编造结果）
- 安全（只能跑测试）
- 通用（自动适配项目类型）

**作用**：
- 执行测试套件
- 测覆盖率
- 报告 pass/fail + 覆盖率 + 缺口

**解决的问题**：
- LLM 编造测试结果（不可信）
- 测试命令限定（防止越权）
- 多语言项目适配

---

## 第三部分：核心原理机制详解（团队必读）

### 机制 1：渐进式加载（虚拟内存式 Token 管理）

**原理**：上下文窗口是稀缺资源。三级加载像 OS 虚拟内存分页——
- Tier 1 元数据（~100 字/技能）始终常驻，保证能被触发
- Tier 2 核心方法论（<2k 字）激活时加载
- Tier 3 详细模式库（可很大）按需 Read，默认不占 Token

**为什么对团队重要**：装 10+ 技能不会拖慢 Agent——元数据总共才 ~1k 字。团队可以放心积累大量领域技能。

### 机制 2：置信度过滤（防假阳性）

**原理**：每个发现打 0-100 分，只报 ≥80。借鉴 asyncRewake 安全审查——**假阳性侵蚀信任**，宁可漏报不可误报。

**为什么对团队重要**：review/审查结果可信，不会被一堆假问题淹没，团队愿意采纳。

### 机制 3：对抗式验证（多视角穷尽）

**原理**：单一视角会漏失败模式。派多个"怀疑者"从不同镜头（正确性/安全/性能/可复现）看同一问题，多数推翻才否决。

**为什么对团队重要**：审查质量从「看一眼」升级到「多角度对抗」，漏判率大幅下降。

### 机制 4：Stop Hook 强制收敛（防半途而废）

**原理**：Agent 想停止时，门禁评估——不达标就 `decision: "block"` 注入新 prompt 强制继续。借鉴 Claude Code Stop Hook。

**为什么对团队重要**：AI 不会「差不多就行」交差，必须达到质量门禁（覆盖率/无 critical/测试过）才结束。

### 机制 5：最小权限工具限定（防越权）

**原理**：每个 Agent 的 `tools` 字段限定可用工具，Tool(param:value) 进一步限定到参数级。reviewer 只读、fixer 只能跑测试、test-runner 只能跑测试命令。

**为什么对团队重要**：安全可控——审查的不会改代码，修复的不会删/推代码，可放心自动化。

### 机制 6：真实执行（不编造）

**原理**：test-runner 用 subprocess 真实跑测试，不让 LLM 编「通过」。这是诚实设计——**结果必须真实**。

**为什么对团队重要**：CI 里的质量门可信，不是 AI 自欺欺人。

---

## 第四部分：团队使用建议

### 按角色推荐

| 团队角色 | 推荐使用 |
|---------|---------|
| **开发** | 写完代码→Code Review Checklist 自审；出 bug→Bug Hunting；写测试→Test Strategy |
| **测试** | 功能测试→Acceptance Testing；集成测试→Integration Testing；查漏→Edge Case Hunting |
| **安全** | 安全审查→Security Patterns；上线前审计→9 模式扫描 |
| **Tech Lead** | PR review→Code Review Checklist；质量闭环→QA Loop 平台 Agent |
| **运维/SRE** | CI/CD→QA Loop 引擎；生产 bug→Bug Hunting |

### 按工作流接入

```
开发完成
   │
   ├─[自审]────── Code Review Checklist（对抗验证）
   ├─[单测]────── Test Strategy（P0-P3 优先级）
   ├─[功能测]──── Acceptance Testing（BDD/验收标准）
   ├─[集成测]──── Integration Testing（契约/mock 策略）
   ├─[边界]────── Edge Case Hunting（5 类清单）
   │
   ▼ 自动化(CI/CD)
[QA Loop 平台 Agent] ──→ orchestrator 编排 reviewer/fixer/test-runner 直到门禁过
   │
   ▼
上线
   │
   ├─[安全]────── Security Patterns（9 模式+25 漏洞类）
   └─[线上bug]──── Bug Hunting（根因分析，防复发）
```

### 团队落地三步

1. **统一真相源**：把 `skillforge/skills/` 作为团队唯一维护点，方法论只维护一份
2. **分发到工具**：按团队工具分发（Cursor `.mdc` / Codex `AGENTS.md` / Claude Code `SKILL.md`）
3. **CI 接入**：把 QA Loop 引擎接进 CI，每次 PR 自动跑审查→修复→测试闭环

### 为什么团队应该采用

| 收益 | 说明 |
|------|------|
| **可复用** | 7 技能 + 4 Agent 跨项目、跨工具通用 |
| **可积累** | 渐进式加载让技能库可持续增长不拖慢 |
| **可自动化** | QA Loop 让质量闭环进 CI，不靠人肉 |
| **可信任** | 置信度过滤 + 真实执行，结果可信 |
| **可安全** | 最小权限工具限定，自动化不越权 |
| **可对齐** | BDD/验收标准让开发和业务对齐 |

---

## 附录：能力与技能/Agent 的完整映射

| Claude Code 能力 | 用在哪些技能/Agent |
|-----------------|-------------------|
| **渐进式技能加载** | 全部 7 技能（三级加载） |
| **asyncRewake 持续审查** | Bug Hunting、Security Patterns、qa-orchestrator |
| **Workflow 对抗验证** | Code Review Checklist、Edge Case Hunting、code-reviewer |
| **置信度过滤** | Bug Hunting、Code Review Checklist、code-reviewer |
| **Markdown Agent 定义** | 全部 4 平台 Agent |
| **Workflow DSL loop** | qa-orchestrator |
| **Stop Hook 强制收敛** | qa-orchestrator |
| **Git-First 隔离** | Integration Testing、bug-fixer |
| **Tool(param:value) 最小权限** | bug-fixer、test-runner、code-reviewer |
| **Convention-over-Config** | 全部（放目录即发现）、Acceptance Testing、test-runner |
| **上下文预算管理** | Test Strategy（不追 100%）、全部技能 |
| **Markdown-as-Configuration** | Acceptance Testing（Gherkin） |

---

*每个技能/Agent 都不是凭空设计，而是 Claude Code 已验证架构模式的具体应用——团队采用即是站在巨人的肩膀上。*

> 相关文档：
> - [SKILLS-OVERVIEW.md](SKILLS-OVERVIEW.md) — 7 技能功能总览
> - [platform-agent/README.md](platform-agent/README.md) — 平台 Agent 架构
> - [USAGE-GUIDE.md](USAGE-GUIDE.md) — 框架使用指南
> - [cross-platform/](cross-platform/) — 三家工具适配
