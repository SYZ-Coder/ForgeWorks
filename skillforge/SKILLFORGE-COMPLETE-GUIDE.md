# SkillForge 技能库完整指南（总集版）

> 本文档是 Claude Code 会话全量内容的导出，**不删减**。涵盖：技能库总览 → 生命周期缺口分析 → 优化路线图 → 实现机制 → 三批技能演进 → 19 个技能完整详解 → 安装验证。
>
> 一份文档看懂整个技能库从"为什么做"到"怎么做"到"怎么用"。
>
> 技能内容跨平台通用（Claude Code / Cursor / Codex），每个技能 = 方法论 + 模式库 + 检查清单 + 自动化脚本，三级渐进加载。

---

## 目录

- [第一部分：技能库总览与价值](#第一部分技能库总览与价值)
- [第二部分：当前技能 × 生命周期覆盖分析](#第二部分当前技能--生命周期覆盖分析)
- [第三部分：优化空间与路线图](#第三部分优化空间与路线图)
- [第四部分：技能实现机制（如何工作）](#第四部分技能实现机制如何工作)
- [第五部分：三批技能演进与联动](#第五部分三批技能演进与联动)
- [第六部分：19 个技能完整详解](#第六部分19-个技能完整详解)
  - [一、7 个原子测试/质量技能](#一7-个原子测试质量技能)
  - [二、6 个生命周期扩展技能](#二6-个生命周期扩展技能)
  - [三、6 个组合流水线/沉淀技能](#三6-个组合流水线沉淀技能)
- [第七部分：技能全景与生命周期映射](#第七部分技能全景与生命周期映射)
- [第八部分：按场景速查表](#第八部分按场景速查表)
- [第九部分：安装与验证](#第九部分安装与验证)

---

# 第一部分：技能库总览与价值

`skillforge/skills` 是 SkillForge 生成的技能库，每个子目录就是一个 Claude Code 技能，结构是标准的三级加载：

```
skillforge/skills/
├── bug-hunting/
│   ├── SKILL.md              ← 正文（<2k字，匹配后才加载）
│   ├── references/*.md       ← 深度资料（按需 Read）
│   └── scripts/*.sh          ← 可执行脚本（跑，不进上下文）
├── test-strategy/
├── security-patterns/
└── ... 共 19 个
```

每个 `SKILL.md` 的 frontmatter 只有 `name` + `description` 两个关键字段，`description` 里带触发短语（如 "fix a bug"、"debug an error"），Claude 靠它做语义匹配。

## 为什么"安装"才能用

关键机制：**Claude Code 启动时只扫描这几个固定目录**找 `SKILL.md`：
- 项目级：`.claude/skills/`（团队共享）
- 用户级：`~/.claude/skills/`（所有项目）
- 插件的 `skills/` 目录

技能放在 `skillforge/skills/` 不在扫描路径上，所以 Claude Code 发现不了 → 不会出现在系统提示里 → 不会自动激活。必须"安装"到上面任一路径。

## 三类技能

| 类别 | 数量 | 技能 |
|------|------|------|
| **原子测试/质量技能** | 7 | Code Review / Test Strategy / Acceptance / Integration / Edge / Bug Hunting / Security |
| **生命周期扩展技能** | 6 | Requirement / Design / Implementation / Regression / Release Ops / Change Impact |
| **组合流水线/沉淀技能** | 6 | Pre-Merge / Bug Resolution / Test Pipeline / Feature Release / SDLC Orchestrator / Postmortem & Tech Debt |

## 核心价值

| 维度 | 解决什么 |
|------|---------|
| **质量闭环** | 不再"打补丁就完事"，bug 必须定位根因+验证+无回归 |
| **高信号** | 审查只报≥80置信度，对抗式验证杀误报 |
| **门禁化** | 组合技能带 PASS/BLOCK、SHIP/HOLD、ACCEPTED/REJECTED，决策可量化 |
| **按需付费** | 元数据常驻不拖慢，用时才加载细节和跑脚本 |
| **业务对齐** | 验收测试从业务需求出发，不只看代码实现 |

---

# 第二部分：当前技能 × 生命周期覆盖分析

把技能对齐到完整生命周期，找出缺口和增强点。

## 覆盖图

| 生命周期阶段 | 覆盖情况 | 覆盖技能 | 缺口 |
|------------|---------|---------|------|
| ① 需求（拆解/澄清/验收标准） | ⚠️ 部分 | Acceptance Testing（偏后置写测试） | 缺独立**需求分析**技能 |
| ② 设计（架构/API/方案评审） | ❌ 无 | — | **完全空白** |
| ③ 开发（实现/TDD/规范） | ❌ 无 | — | **完全空白** |
| ④ Review | ✅ 强 | Code Review Checklist、Pre-Merge Quality | 缺 PR 描述/变更影响生成 |
| ⑤ 测试 | ✅ 强 | Test Pipeline（策略→单元→验收→集成→边界） | 完整 |
| ⑥ Bug 修复 | ✅ 强 | Bug Hunting、Bug Resolution | 完整 |
| ⑦ 再测试验收 | ⚠️ 部分 | Acceptance Testing | 缺**回归验收**专门技能 |
| ⑧ 上线 | ⚠️ 部分 | Feature Release（到"可上线"为止） | 缺**发布运维**（灰度/回滚/监控） |

## 核心结论

现有技能库把 **"Review→测试→Bug修复"** 这段打磨得很扎实，但 **"需求→设计→开发"** 前段和 **"发布运维→上线后"** 后段是真空。**中间强、两头弱。**

---

# 第三部分：优化空间与路线图

## 缺口技能建议（按优先级）

### 🔴 P0 — 补齐前段（开发提效最大头）

**1. Requirement Analysis（需求分析）**
- 价值：开发前就把需求拆清，避免"做到一半发现理解错了"
- 内容：需求拆解（INVEST 原则）、澄清问题清单、验收标准**前置**、影响范围评估、用户故事映射
- 衔接：输出直接喂给 Acceptance Testing 的 Given/When/Then

**2. Design & API Design（设计与接口设计）**
- 价值：契约优先，先定接口再写代码，减少返工
- 内容：技术方案模板、API 契约设计（OpenAPI）、数据模型设计、方案评审清单、权衡记录（ADR）
- 当前**最大空白**，设计阶段错了后面全错

**3. Implementation Guide / TDD Loop（开发规范）**
- 价值：实现阶段就有质量抓手，而不是等 review
- 内容：TDD 红绿循环、提交规范（Conventional Commits）、小步提交、worktree 隔离开发

### 🟡 P1 — 补齐后段和横切

**4. Change Impact Analysis（变更影响分析）**
- 价值：每次改动自动评估"会影响哪些依赖方/测试/功能"，喂给回归测试
- 现在散在 Bug Resolution Stage 4，应抽成独立技能，review/merge/release 都复用
- 输出：影响面清单（调用方、依赖方、测试用例、文档）

**5. Regression Acceptance（回归验收）**
- 价值：bug 修完 / 功能改完后的**专门验收闭环**，区别于首次验收
- 内容：影响面测试 + 回归套件 + 冒烟测试 + 验收标准复检

**6. Release Ops（发布运维）**
- 价值：Feature Release 到"可上线"就停了，缺真正的发布动作
- 内容：灰度发布策略、回滚预案、发布前 checklist、监控告警配置、发布后健康验证、changelog 自动生成

### 🟢 P2 — 编排层和沉淀

**7. SDLC Orchestrator（全流程编排）**
- 价值：一条命令从需求走到上线，像 Feature Release 但**起点是需求**
- 编排：Requirement → Design → Implementation → Pre-Merge → Test Pipeline → Bug Resolution(如需) → Regression Acceptance → Release Ops
- 是"帮助开发人员提效"的**总入口**

**8. Postmortem & Tech Debt（知识沉淀）**
- 价值：bug 修完不复盘等于白修
- 内容：事故复盘模板（5 whys、时间线、根因、改进项）、技术债登记与优先级

## 现有技能的增强点

| 技能 | 当前不足 | 建议增强 |
|------|---------|---------|
| Feature Release | 起点是"开发完成"，前段真空 | 前置接入 Requirement + Design，变成全流程 |
| Pre-Merge Quality | 只发现不修复 | 加 `--fix` 模式 |
| Bug Resolution | 硬上限 3 次迭代 | 改为按置信度和回归风险动态决策 |
| Code Review Checklist | 只审代码 | 复用其对抗式验证去**审设计/审需求** |
| 全部组合技能 | 无可观测 | 输出 metrics（缺陷密度、门禁通过率、覆盖率趋势） |

## 补齐后的理想流程

```
需求 ──→ 设计 ──→ 开发 ──→ Review ──→ 测试 ──→ Bug修复 ──→ 回归验收 ──→ 上线 ──→ 复盘
 │         │        │        │          │          │            │          │        │
Requirement  Design  Implement  Pre-Merge  Test     Bug         Regression   Release  Postmortem
 Analysis    & API   Guide/TDD  Quality    Pipeline Resolution  Acceptance   Ops
 │         │        │        │          │          │            │
 └──── 验收标准前置（喂给后续所有验收环节） ────────────────────┘
         └──── Change Impact Analysis（review/merge/release 共享）────┘
                              ↑
                   SDLC Orchestrator 一条龙编排
```

## 落地优先级建议

**第一批（提效最大、缺口最痛）**：Requirement Analysis + Design & API Design + Change Impact Analysis
- 理由：前段空白导致返工是最大浪费；变更影响分析能让现有 review/测试/回归全部联动

**第二批**：Implementation Guide/TDD + Regression Acceptance + Release Ops
- 理由：补齐开发和上线后段，形成闭环

**第三批**：SDLC Orchestrator + Postmortem
- 理由：编排和沉淀，等原子技能齐了再做编排才有意义

---

# 第四部分：技能实现机制（如何工作）

这问到了三层：**文件怎么组织（实现）→ Claude Code 怎么用它（机制）→ 触发后实际产生什么（效果）**。

## 一、实现方式：三级渐进加载的文件结构

每个技能不是一个配置文件，而是**一个目录 + 三类文件**，对应三级加载：

```
requirement-analysis/
├── SKILL.md                        ← Tier 1+2：元数据 + 正文
├── references/requirement-templates.md   ← Tier 3：深度资料
└── scripts/extract-acceptance-criteria.sh ← 可执行：跑了取输出
```

| 文件 | 内容 | 何时进上下文 | 耗 Token？ |
|------|------|------------|-----------|
| `SKILL.md` frontmatter（name+description） | ~100字触发短语 | **始终常驻**（Tier 1） | 平时就花这点 |
| `SKILL.md` body（方法论正文） | <2k字步骤 | 匹配后**才读**（Tier 2） | 用时才花 |
| `references/*.md` | 深度模式库/模板 | body 里指向时**按需 Read**（Tier 3） | 真需要才花 |
| `scripts/*.sh` | 自动化脚本 | **执行取输出**，源码不进上下文 | 0 Token（只取stdout） |

**核心设计**：能力可以无限增长，但平时只常驻每个技能 ~100 字的 description。装 10 个技能才 ~1k 字，不拖慢 Agent。

## 二、采用的方式：方法论编码 + 门禁化 + 复用

这批技能不是"提示词模板"，而是把**工程方法论固化成可执行的流水线**。具体方式：

### 方式 1：frontmatter 的 description 当"触发器"
```yaml
description: This skill should be used when the user asks to "analyze this requirement",
  "break down the requirement", "clarify requirements", "acceptance criteria upfront"...
```
带引号的具体短语，让 Claude 的语言理解能**语义匹配**（不是关键词匹配）。你说"理清验收标准"也能命中，不一定要说原文。

### 方式 2：body 把方法论编码成有序步骤 + Gate
比如 Requirement Analysis 的 body 是：
```
Step 1 复述需求 → Step 2 INVEST拆解 → Step 3 歧义猎杀
→ Step 4 验收标准前置 → Step 5 影响范围 → Step 6 DoD
→ Gate: READY FOR DESIGN | BLOCKED
```
不是泛泛而谈"分析需求"，而是**强制走完 6 步并给出通过/阻塞判断**。

### 方式 3：body 只是"指针"，深度内容惰性加载
body 里写：
```markdown
For INVEST walkthrough and ambiguity question bank, consult references/requirement-templates.md
For automated extraction, use scripts/extract-acceptance-criteria.sh
```
真正要那 30 个歧义问题时才 Read references；要扫需求文档时才跑脚本。**平时 0 占用**。

### 方式 4：显式复用，不重复造轮子
- Design 的对抗式评审 → 显式复用 Code Review Checklist 的多视角/对抗式验证模式
- Change Impact 的集成点 → 显式列出"喂给 Pre-Merge / Test Pipeline / Regression / Release"
- Requirement 的验收标准 → 显式"喂给 Acceptance Testing 的 Given/When/Then"

这样技能织成一张网，而不是孤立工具。

## 三、运行机制：Claude Code 怎么用它（6 阶段）

以你说"帮我拆解这个退款需求，理清验收标准"为例：

```
①发现     ②元数据常驻        ③语义匹配      ④激活加载      ⑤按需深挖        ⑥输出
扫描目录 → 系统提示里只有     → 你说话，Claude → 读SKILL.md   → Read references → 走完6步
          name+description    自主判断命中    的body         /跑脚本           给Gate判断
          (~100字)            Requirement     (Tier2)        (Tier3)
```

**关键点**：③ 这步 Claude Code **不另设分类器模型**，是 Claude 自己看你的话 + 系统提示里所有技能的 description，用语言理解判断该用哪个。所以 description 写得好不好直接决定触发准不准。

### 三种触发方式

| 触发 | 含义 | 例子 |
|------|------|------|
| `user-slash` | 用户显式输入 `/技能名` | `/bug-hunting` |
| `claude-proactive` | Claude 自主判断相关并调用 | 用户说"这里为啥报空指针"→ 自动激活 bug-hunting |
| `nested-skill` | 一个技能引用另一个 | pre-merge-quality 内部引用 Code Review |

## 四、技能效果：触发后实际产生什么

### Requirement Analysis 触发后
```
## Requirement Analysis
### Restatement: [复述确认理解]
### Stories (INVEST-checked): [拆成的故事列表]
### Clarification Backlog: [N个待向业务方澄清的问题]  ← 强制逼出歧义
### Acceptance Criteria (Given/When/Then): [每故事1+条]
### Impact Scope: [动的模块/依赖/下游消费方]
### Definition of Done: [完成清单]
### Gate: READY FOR DESIGN | BLOCKED — 有未澄清问题
```
**效果**：开发前就把"做错需求"的风险消除——逼出所有歧义并转成待澄清问题，验收标准前置，还能阻塞下游直到澄清。这是返工成本最低点。

### Design & API Design 触发后
```
## Design & API Design
### API Contract: [端点+schema+错误目录+幂等+版本]
### Data Model: [实体/索引/约束/迁移可回滚方案]
### ADRs: [每个决策的背景/选项/决定/后果]
### Adversarial Review: [6镜头审过，N个风险]
### Gate: DESIGN APPROVED | REJECTED
```
**效果**：
- 契约先行——消费方可立即对着契约开发
- 破坏性变更**强制**有迁移路径（expand-then-contract 零停机）
- 对设计做对抗式评审——设计阶段改比实现后改便宜 10×

### Change Impact Analysis 触发后
```
## Change Impact Analysis
### Change Surface: [符号+改动类型+基线风险]
### Blast Radius: [N直接调用方, M传递调用方, K消费方]   ← 跑trace-impact.sh得到
### Test Impact: [必须跑的集合, 必须更新的集合]
### Regression Risk: [score/100 — Low/Medium/High]
### Recommendation: PROCEED | PROCEED WITH FULL REGRESSION | HOLD
```
**效果**：
- 把"diff"升级成"依赖图"——知道改一个函数会波及谁
- **特别标记"行为修改"为最高风险**（签名不变结果变了，编译器抓不到）
- 区分"测试失败是真回归"还是"测试断言了旧行为该更新"
- 一份输出复用于 review/测试/回归/发布四个环节

## 五、三个技能联动的整体效果

单独看每个是方法论，**联动起来才是"提效"**：

```
Requirement ──验收标准──→ Acceptance Testing（验收直接复用，不重新想）
Design       ──API契约──→ Integration Testing（契约测试直接用契约做种子）
Change Impact──必须跑测试集→ Pre-Merge / Test Pipeline（不用人工挑该跑哪些）
```

| 痛点 | 之前 | 现在 |
|------|------|------|
| 做到一半发现理解错需求 | 写完才验收 | 需求阶段就前置验收标准 + 阻塞 |
| 接口改了下游崩 | 上线才发现 | 契约优先 + 对抗式设计评审 |
| 改一个函数炸三个服务 | 靠记忆猜影响 | trace-impact 自动追踪爆炸半径 |
| 不知道该跑哪些回归测试 | 全跑或漏跑 | Change Impact 给"必须跑集" |
| 设计决策没记录 | "当初为啥这么定？" | ADR 留痕 |

## 六、一句话总结

**实现**：目录化三级加载（元数据常驻 / 正文按需 / 脚本只取输出）
**方式**：方法论编码成有序步骤 + Gate 门禁 + 显式复用现有技能
**机制**：Claude 用语义匹配自主激活，无独立分类器，零额外成本
**效果**：把"需求→设计→影响分析"从"靠经验拍脑袋"变成"可执行流水线 + 通过/阻塞判断"

---

# 第五部分：三批技能演进与联动

## 第一批：补齐前段和横切（3 个）

```
skillforge/skills/
├── requirement-analysis/          #8 需求分析
│   ├── SKILL.md
│   ├── references/requirement-templates.md   # INVEST/歧义问题库/DoD模板
│   └── scripts/extract-acceptance-criteria.sh # 扫描需求文本提取验收标准
│
├── design-api-design/             #9 设计/接口设计
│   ├── SKILL.md
│   ├── references/design-checklist.md         # API规则/错误目录/ADR/迁移模式
│   └── scripts/scan-api-contract.sh           # OpenAPI 契约缺口扫描
│
└── change-impact-analysis/         #10 变更影响分析
    ├── SKILL.md
    ├── references/impact-categories.md       # 改动类型/爆炸半径矩阵/风险评分
    └── scripts/trace-impact.sh               # 追踪调用方/测试/配置/文档
```

### 三个技能的核心定位

| 技能 | 解决什么 | 位置 | 衔接 |
|------|---------|------|------|
| **Requirement Analysis** | 验收标准**前置**，消除"做错需求" | 最前端 | 输出验收标准喂给 Acceptance Testing、影响范围喂给 Change Impact |
| **Design & API Design** | 契约优先 + ADR + 对抗式设计评审 | 需求之后、开发之前 | API 契约成为 Integration Testing 契约测试的种子 |
| **Change Impact Analysis** | 追踪**爆炸半径**，回归联动 | 横切全流程 | 复用于 Pre-Merge / Test Pipeline / Regression / Release |

### 关键设计决策（与现有技能库一致）

1. **三级加载**：每个 SKILL.md body <2k 字，深度内容放 references，可执行放 scripts
2. **触发短语**：frontmatter description 带引号触发短语，保证语义匹配准确
3. **门禁化**：三个技能都有 Gate（READY FOR DESIGN / DESIGN APPROVED / PROCEED 建议）
4. **复用而非重复**：Design 的对抗式评审显式复用 Code Review Checklist；Change Impact 显式列出喂给哪些下游技能
5. **行为修改 = 最高风险**：Change Impact 特别强调"签名不变结果变了"是最危险改动

## 第二批：补齐开发和上线后段（3 个）

```
skillforge/skills/
├── implementation-guide/            #10 开发实现
│   ├── SKILL.md
│   ├── references/implementation-patterns.md   # TDD按类型/提交规范/测试设计/自检清单
│   └── scripts/pre-review-check.sh            # 跑测试+lint+type-check 门禁
│
├── regression-acceptance/          #11 回归验收
│   ├── SKILL.md
│   ├── references/regression-strategies.md    # 回归vs旧断言决策树/冒烟选型/flake处理
│   └── scripts/run-regression.sh              # 分层回归集（含--smoke）
│
└── release-ops/                    #12 发布运维
    ├── SKILL.md
    ├── references/release-runbook.md          # 策略对比/golden signals/回滚矩阵/changelog模板
    └── scripts/generate-changelog.sh          # 从 conventional commits 生成 changelog
```

### 第二批三个技能的核心定位

| 技能 | 解决什么 | 生命周期位置 | 衔接 |
|------|---------|-----------|------|
| **Implementation Guide** | 开发阶段就有质量抓手（TDD），填补"设计→review"中间空白 | 设计之后、review之前 | 承接 Design 契约，产出到 Code Review 的可审代码 |
| **Regression Acceptance** | 改动后闭环验证"没破坏别的"，区别于首次验收 | bug修复/功能改完之后、合并之前 | 消费 Change Impact 的 must-run 集，喂给 Pre-Merge 证据 |
| **Release Ops** | 把"可上线"延伸到"上线后健康验证"，补齐发布运维后段 | Feature Release 之后 | 消费 SHIP 决策，复用 Regression 的冒烟集 |

### 关键设计亮点

1. **Implementation Guide 的 TDD 强制性**：TDD 不是可选项，是核心步骤——价值在于"测试先行的顺序"而非测试数量。显式反模式"先实现后补测试"
2. **Regression Acceptance 的核心区分技能**：测试在改动后失败时，强制走决策树区分"断言旧行为该更新"还是"真回归该拒绝"，默认不确定时当真回归（安全优先）
3. **Release Ops 的"回滚预案部署前定好"**：事故中没法冷静思考，回滚方法+触发阈值+负责人必须在部署前填好并测试；没有干净回滚路径就不发
4. **三技能的脚本都做实际工作**：pre-review-check 真跑测试+lint+type 门禁；run-regression 支持 `--smoke` 分层；generate-changelog 真从 git 提取 conventional commits
5. **完全复用现有技能**：织成一张网

## 第三批：编排层和沉淀（2 个）

```
skillforge/skills/
├── sdlc-orchestrator/              #14 全流程主编排器
│   ├── SKILL.md
│   ├── references/orchestration-flow.md   # 阶段交接契约/skip规则/上下文前传
│   └── scripts/pipeline-checklist.sh      # 打印可跟踪的阶段清单
│
└── postmortem-tech-debt/          #15 复盘与技术债
    ├── SKILL.md
    ├── references/postmortem-templates.md # 复盘模板/5Whys/债登记schema/优先级
    └── scripts/scan-tech-debt.sh           # 扫 TODO/FIXME/HACK 生成债登记草稿
```

### 第三批两个技能的核心定位

| 技能 | 解决什么 | 位置 | 衔接 |
|------|---------|------|------|
| **SDLC Orchestrator** | 一次触发从需求走到生产，主编排器 | 跨全流程（超集） | 编排所有 13 个原子技能 + 4 个流水线；Change Impact 作横切暗流 |
| **Postmortem & Tech Debt** | 事后沉淀——事故不复盘等于白修，债不登记会静默累积 | SDLC 收口闭环 | 每条行动项/债务映射回某个技能阶段，闭合"事故→更强技能"环 |

### 关键设计亮点

1. **SDLC Orchestrator 的"横切暗流"设计**：Change Impact Analysis 不作为编号阶段，而是每个动代码的阶段都调用它提供 must-run 集/爆炸半径/风险分
2. **Bug Resolution 作为条件循环（Stage 5b）**：任何阶段发现缺陷时触发，闭环后回到原阶段重跑门禁，上限 3 次
3. **Postmortem 的"无指责"硬规则**：行动项必须改系统而非改人，"人为错误"是症状不是根因；用 5 Whys 追到系统级
4. **技术债"利息×触近度×关键度"评分**：≥7 现在还 / 4-6 排进迭代 / ≤3 择机——杜绝"整体重构冲刺"反模式
5. **闭环反馈到 SDLC**：每条债/行动项映射回技能阶段，让登记表成为**技能改进待办**

## 三批演进汇总

| 批次 | 技能 | 补齐环节 |
|------|------|---------|
| 第一批 | Requirement / Design / Change Impact | 需求前段 + 设计 + 横切影响 |
| 第二批 | Implementation / Regression / Release Ops | 开发中段 + 回归 + 上线后段 |
| 第三批 | SDLC Orchestrator / Postmortem | 全流程编排 + 知识沉淀 |

**文件统计**：19 个 SKILL.md + 17 个 references + 13 个脚本，全部通过 `bash -n` 语法自检。

---

# 第六部分：19 个技能完整详解

> 每个技能包含四部分：**详情介绍**（是什么/机制）· **功能介绍**（做什么/方法论）· **适用场景**（何时用）· **使用方式**（怎么触发/怎么衔接）。

## 一、7 个原子测试/质量技能

---

### 1. Code Review Checklist（代码审核）

#### 详情介绍
系统化代码审查技能，核心理念是**高信号**——只报置信度 ≥80 的问题，杜绝假阳性侵蚀信任。它不是简单的"读一遍代码找问题"，而是用经过验证的 5 种审查模式对抗式地验证每个发现。位于 `code-review-checklist/`，含 references（模式详解）。

#### 功能介绍
**5 种质量模式**：
1. **对抗式验证（单票）**：派多个独立"怀疑者"试图推翻每个发现，多数推翻即否决，默认"不确定就推翻"——过滤"看起来对其实错"的发现
2. **多视角验证**：正确性/安全/性能/可复现 4 个不同镜头，冗余视角抓不到的失败模式
3. **评委团**：生成 N 个独立方案，评分后合成胜者 + 嫁接次优方案优点——适合架构决策
4. **循环到枯竭**：持续审查直到连续 K 轮无新发现，用 seen 集合去重
5. **完整性批判**：最后一道"还漏了什么"

**5 个审查维度**：正确性 / 安全 / 质量 / 规范 / 测试

**置信度评分**：0 假阳性 / 50 真但次要 / 75 高置信 / 100 已确认，**只报 ≥80**。

#### 适用场景
- PR review、同事提交深度审查
- 提交前自审
- 架构方案选型对比
- 关键业务改动审查（支付/认证）
- 定期代码质量巡检

#### 使用方式
- **触发**："review my code"、"check this PR"、"find issues"、"audit this code"，或直接说"帮我审查这段代码"
- **不适用**：静态类型/lint 能查的用工具，团队特定规范需配合 CLAUDE.md
- **衔接**：Pre-Merge Quality Stage 1 调用它；Design 评审也复用其对抗式验证模式
- **脚本**：无独立脚本，但 Design/Security 等技能的对抗验证复用其方法论

---

### 2. Test Strategy（测试策略）

#### 详情介绍
在写测试**之前**先设计测试策略，确保覆盖全面，避免"想到哪测到哪"。核心理念：**先规划再写，覆盖无缺口**。位于 `test-strategy/`，含 references（测试模式库 + 覆盖率策略）和 2 个脚本。

#### 功能介绍
**4 步方法论**：
1. **目标分析**：识别公开接口，分类（纯函数/有状态/异步/IO），映射输入输出域
2. **类别选择**：单元 / 集成 / 属性 / 边界 / 错误路径
3. **优先级**：P0 关键路径（绝不能坏）/ P1 常见场景 / P2 边界错误 / P3 防御
4. **覆盖率目标**：行 ≥80%（P0/P1）、分支 ≥70%，**不追 100%**（最后 10-20% 成本指数级）

#### 适用场景
- 新模块/新功能设计测试方案
- 补覆盖率（不知道从哪补）
- TDD 开发前规划
- 重构前补测试保护

#### 使用方式
- **触发**："write tests"、"add coverage"、"how to test this"、"test strategy"、"what tests should I write"
- **不适用**：集成测试用 Integration Testing，验收用 Acceptance Testing，边界发现用 Edge Case Hunting
- **衔接**：Test Pipeline Stage 1 调用定策略；Implementation Guide 按 P0/P1 写测试
- **脚本**：`scripts/run-tests.sh`（自动识别项目类型跑测试）、`scripts/analyze-coverage.sh`（分析覆盖率）

---

### 3. Acceptance Testing（验收测试）

#### 详情介绍
验证软件是否满足**业务需求**——做的是客户真正需要的事，而非代码层面"能跑通"。核心理念：**业务驱动**，用业务语言而非代码黑话。位于 `acceptance-testing/`，含 references（BDD 模板）。

#### 功能介绍
**4 步方法论**：
1. **提取验收标准**：Given/When/Then，每条标准 = 一个验收测试
2. **定义用户故事**：As a... I want... So that...
3. **选格式**：BDD（Gherkin）/ Spec-by-Example / Checklist / Example Mapping
4. **映射端到端业务流程**：下单→支付→发货→退款

**BDD/Gherkin 模式**：用自然语言写场景，作为活规范（测试通过 = 需求满足）。

#### 适用场景
- 验证功能是否满足业务需求
- BDD/验收测试开发
- 与产品/业务方对齐验收标准
- 用户故事拆解测试

#### 使用方式
- **触发**："acceptance tests"、"business requirements"、"BDD"、"Gherkin"、"user story testing"、"does this meet requirements"
- **不适用**：单元测试用 Test Strategy，性能/安全测试不在范围
- **衔接**：Test Pipeline Stage 3 调用；Requirement Analysis 的验收标准直接喂给它；Regression Acceptance 复检验收
- **脚本**：无独立脚本（BDD 框架由项目自带的 Cucumber 等执行）

---

### 4. Integration Testing（集成测试）

#### 详情介绍
多组件交互的集成测试方法论——这是 Test Strategy 之外最易缺失的环节。核心理念：验证组件**协同工作**正确，区别于单元测试（隔离逻辑）。位于 `integration-testing/`，含 references（依赖策略）和脚本。

#### 功能介绍
**3 步方法论**：
1. **识别集成点**：服务间调用、数据库、消息队列、外部 API、共享状态
2. **选测试边界**：窄集成（一组件+直接依赖）起步，信心增长后扩到宽集成（多服务）
3. **依赖策略决策**：每依赖选 Real / Mock / Fake / Record-Replay

**契约测试（Consumer-Driven Contracts）**：解决"服务 B 改 API → B 测试过 → A 生产崩"——消费者记录期望，提供者在 CI 验证契约。

#### 适用场景
- 测试服务间交互
- API 契约/兼容性验证
- 测试环境搭建（testcontainers/compose）
- 多服务数据流验证
- mock/stub 策略决策

#### 使用方式
- **触发**："integration tests"、"contract testing"、"mock strategy"、"testcontainers"、"multi-service test"、"API contract"
- **最大坑（#1 杀手）**：**过度 mock** → 测试过但生产崩，优先用真实依赖
- **衔接**：Test Pipeline Stage 4 调用；Design 的 API 契约是契约测试的种子
- **脚本**：`scripts/setup-test-env.sh`（多服务测试环境搭建）

---

### 5. Edge Case Hunting（边界猎杀）

#### 详情介绍
系统性找出测试和代码遗漏的边界、异常、隐藏场景——上线后出 bug 的最大来源。核心理念：**专找"没想到的"**。位于 `edge-case-hunting/`，含 references（边界 checklist）。

#### 功能介绍
**5 大类边界**：
1. **数值边界**：0/空/null、最大最小、负数、溢出、off-by-one、Unicode、超大输入
2. **状态转换**：转换前后、并发修改、中断部分状态、循环依赖、重入
3. **环境条件**：时序/超时/竞态、规模、时区/编码、网络（分区/延迟/丢包/重复）、资源耗尽
4. **隐藏假设**（最隐蔽）：假设输入格式、假设外部服务总返回、假设顺序、假设单线程
5. **横切关注**：安全、性能、兼容性边界

#### 适用场景
- 测试写完后查漏补缺
- 上线前最后一道检查
- 涉及金钱/并发/外部依赖的敏感逻辑
- 压测前场景梳理

#### 使用方式
- **触发**："find edge cases"、"boundary conditions"、"what could go wrong"、"missing test scenarios"、"stress test"、"race conditions"
- **不适用**：设计测试策略用 Test Strategy，已知常规测试不在此范围
- **衔接**：Pre-Merge Quality Stage 2、Feature Release Stage 5、Test Pipeline Stage 5 都调用它
- **脚本**：无独立脚本（边界靠分析，非扫描）

---

### 6. Bug Hunting（bug 追踪）

#### 详情介绍
系统化 bug 定位与修复方法论 + 30+ 常见 bug 模式库，根治"只修症状不修根因"。核心理念：**复现→追踪→根因→修→验**。位于 `bug-hunting/`，含 references（bug 模式库 + 语言调试策略）和脚本。

#### 功能介绍
**五步法**：
1. **Reproduce**：精确错误 + 复现条件 + 确认可复现
2. **Trace**：从错误点反向追踪调用链、数据流、所有触发路径
3. **Root cause**：什么不变量被破坏？置信度 0-100。找**所有**边界
4. **Fix the root cause**：非症状，最小且精准
5. **Verify**：跑测试、查回归、确认所有触发已处理

**置信度评分**：0 推测 / 50 可能未验证 / 80 强证据 / 100 可演示复现，**只有 ≥80 才动手修**。

**30+ bug 模式**：空指针 / 竞态并发 / 内存资源 / 逻辑错误 / 错误处理失败 / 输入校验 / 状态管理 / API集成 / 浮点数值 / 资源泄漏。

#### 适用场景
- 运行时错误（空指针、越界、KeyError）
- 偶发性 bug（高并发下偶尔失败）
- 竞态/并发问题、内存/资源泄漏
- 逻辑错误（计算/分页/金额错乱）
- **修复后又复发**（说明一直在修症状）

#### 使用方式
- **触发**："fix a bug"、"debug an error"、"trace a crash"、"find root cause"、"null pointer"、"race condition"
- **不适用**：生产日志分析/可观测性另需补充，纯架构问题不在范围
- **衔接**：Bug Resolution Pipeline Stage 1 调用；Postmortem 复用其根因方法论
- **脚本**：`scripts/trace-error.sh`（自动追踪错误抛出点/处理点/近期 git 改动）

---

### 7. Security Patterns（安全审查）

#### 详情介绍
9 类快速模式预筛 + 25+ OWASP 漏洞类别的安全审查。核心理念：**对注入和静默失败零容忍**。位于 `security-patterns/`，含 references（漏洞类库）和脚本。

#### 功能介绍
**9 类快速模式预筛**（正则/子串扫代码改动）：
1. 命令注入（`os.system`、`subprocess(shell=True)`）
2. XSS（`innerHTML`、`dangerouslySetInnerHTML`）
3. eval/Function 危险用法
4. 不安全反序列化（`pickle.loads`、`yaml.load`）
5. SQL 注入（字符串拼接、f-string）
6. 硬编码密钥
7. 路径穿越
8. 弱加密（MD5/SHA1 用于密码）
9. 危险命令（`rm -rf /`、fork bomb 等）

**25+ OWASP 漏洞类**：注入 / XSS·CSRF·SSRF / 认证授权 / 数据泄露 / 加密失败 / 反序列化 / 配置 / 依赖漏洞 / DoS 资源耗尽。

#### 适用场景
- 处理用户输入（表单/URL/参数进数据库/命令）
- 认证/授权逻辑（登录/JWT/session）
- 文件操作（上传/下载/路径拼接）
- 外部数据反序列化、密钥管理
- 上线前安全审计

#### 使用方式
- **触发**："check security"、"find vulnerabilities"、"injection"、"XSS"、"is this code secure"、"OWASP"
- **不适用**：渗透测试（这是代码层审查非黑盒），合规审计需专门工具
- **衔接**：Pre-Merge Quality Stage 3、Feature Release Stage 6 调用
- **脚本**：`scripts/scan-patterns.sh`（自动扫 9 类危险模式）

---

## 二、6 个生命周期扩展技能

---

### 8. Requirement Analysis（需求分析）

#### 详情介绍
在设计与编码**之前**拆解需求，找出歧义、前置验收标准、评估影响范围——根治"做错了需求"。是整个 SDLC 的最前端，输出直接喂给 Acceptance Testing 和 Design。核心理念：**先澄清再做**（需求返工成本最低点）。位于 `requirement-analysis/`，含 references 和脚本。

#### 功能介绍
**6 步方法论**：
1. **复述需求**确认理解（复述不清 = 需求模糊）
2. **INVEST 拆解**故事（独立/可协商/有价值/可估/小/可测）
3. **歧义猎杀** → 澄清问题清单（主动找**没说**的：边界、隐含假设、非功能、范围外）
4. **验收标准前置**（Given/When/Then，覆盖成功+失败路径）
5. **影响范围评估**（动哪些模块/依赖/下游）
6. **完成定义（DoD）**清单

**核心原则**：默认**需求上绝不猜**——记成待澄清问题。

#### 适用场景
- 接到新需求、功能立项
- 需求模糊或有歧义
- 与产品/业务方对齐验收标准
- 评估改动影响面

#### 使用方式
- **触发**："analyze this requirement"、"break down the requirement"、"clarify requirements"、"acceptance criteria upfront"、"INVEST"、"definition of done"
- **门禁**：READY FOR DESIGN（澄清完、验收标准写好）/ BLOCKED（有未澄清问题）
- **不适用**：这里不设计"怎么做"（用 Design），不写实现
- **衔接**：验收标准喂给 Acceptance Testing；影响范围喂给 Change Impact Analysis
- **脚本**：`scripts/extract-acceptance-criteria.sh`（扫需求文本提取 Given/When/Then 句、规范陈述、歧义词）

---

### 9. Design & API Design（设计/接口设计）

#### 详情介绍
编码前设计解决方案：契约优先的 API 设计、数据模型、ADR 架构决策记录，并用对抗式评审审设计。位于需求分析（做什么）和实现（怎么写）之间。核心理念：**契约优先，决策留痕**——设计阶段改比实现后改便宜 10×。位于 `design-api-design/`，含 references 和脚本。

#### 功能介绍
**5 步方法论**：
1. **复述问题**（承接 Requirement 的验收标准）
2. **契约优先 API 设计**：端点 + 请求/响应 schema + 错误目录 + 幂等 + 版本
3. **数据模型设计**：实体/索引/约束/迁移可回滚
4. **ADR 记录决策**：背景/选项/决定/后果
5. **对抗式设计评审**：正确性/失败/规模/变更/安全/可观测 6 镜头

**设计反模式**（出现即驳回）：无错误契约 / 破坏性变更无迁移路径 / 紧耦合 / 契约藏副作用 / 无 ADR 的真决策。

#### 适用场景
- 新功能技术方案设计
- API / 数据模型设计
- 架构决策选型对比
- 接口契约评审

#### 使用方式
- **触发**："design the solution"、"API design"、"data model"、"architecture decision"、"ADR"、"contract-first"、"OpenAPI"、"review this design"
- **门禁**：DESIGN APPROVED / REJECTED
- **不适用**：只定义契约，不写实现细节；破坏性变更必须有迁移方案（强制）
- **衔接**：API 契约成为 Integration Testing 契约测试的种子；Implementation 按 1:1 实现契约
- **脚本**：`scripts/scan-api-contract.sh`（扫 OpenAPI 找重复 operationId/未版本化路径/PII 字段）

---

### 10. Implementation Guide（开发实现）

#### 详情介绍
桥接设计与审查：用 TDD 红绿重构循环、按契约实现、小步提交，让代码到 review 时已有测试且符合契约——根治"先实现后补测试"。位于 Design（怎么做）和 Code Review 之间。核心理念：**小步、每步验证**。位于 `implementation-guide/`，含 references 和脚本。

#### 功能介绍
**6 步方法论**：
0. **承接**（契约 + 验收标准 + 影响范围齐全才动手）
1. **TDD 红绿重构循环**：红=写一个失败测试编码一条行为 → 绿=最小实现 → 重构=不改行为优化
2. **契约驱动实现**：错误目录每条 → 实现 + 测试；不静默偏离契约
3. **小步提交**（Conventional Commits：feat/fix/refactor/test/docs/chore，一逻辑变更一提交）
4. **worktree 隔离**并发改动
5. **对齐项目规范**（CLAUDE.md / lint / 既有风格）
6. **评审前自检**（验收全过、lint/type 干净、must-run 测试集绿）

**反模式**：先实现后补测试 / 大块实现 / 越界实现（YAGNI）/ 测试耦合私有内部 / 静默偏离契约。

#### 适用场景
- 按设计实现新功能
- TDD 开发循环
- 重构（保持测试绿的循环）

#### 使用方式
- **触发**："implement this feature"、"write the code"、"TDD"、"red green refactor"、"code this up"、"follow the design"、"implement the API contract"
- **门禁**：READY FOR REVIEW / BLOCKED
- **不适用**：不设计（用 Design）；实现中发现契约错 → 回 Design 改 ADR，不静默偏离
- **衔接**：承接 Design 契约；产出到 Code Review 的可审代码
- **脚本**：`scripts/pre-review-check.sh`（跑测试 + lint + type-check 门禁）

---

### 11. Regression Acceptance（回归验收）

#### 详情介绍
改动（bug 修复或功能修改）**之后**的闭环验证：确认改动有效、没破坏别的、验收标准仍成立。区别于首次 Acceptance Testing（验证新行为）——这个验证**既有行为在改动后存活**。根治"修好了但崩了三处"。核心理念：**改动不得退化已工作的行为**。位于 `regression-acceptance/`，含 references 和脚本。

#### 功能介绍
**7 步方法论**（三轴同时验证）：
1. **承接**（改动 + 验收标准 + 来自 Change Impact 的 must-run/must-update 集）
2. **验证改动本身**（复现 case 过、契约匹配、边界都处理）
3. **跑 must-run 回归集**（changed-code 测试全绿）
4. **区分 must-update 测试失败**：断言旧行为（更新测试）还是真回归（改动错）
5. **冒烟关键路径**（含出 bug 的路径 + 核心业务流）
6. **复检验收标准**（之前过的场景仍过）
7. **决策**：ACCEPTED 合并 / REJECTED 回退

**核心区分技能**：测试改动后失败时——断言旧（被有意改掉）行为→更新测试；断言不应变行为→真回归→拒绝改动；不确定→默认当真回归调查（安全优先）。

#### 适用场景
- bug 修完验证
- 功能改动后回归确认
- 合并/发布前的最终证据

#### 使用方式
- **触发**："verify the fix"、"regression test"、"did this break anything"、"confirm no regression"、"re-accept after change"、"smoke test after change"、"post-fix verification"
- **门禁**：ACCEPTED / REJECTED
- **不适用**：不替代测试执行，只做"该跑哪些+怎么判"；无 Change Impact 时 must-run 是猜的→先做影响分析
- **衔接**：消费 Change Impact 的 must-run 集；喂给 Pre-Merge 证据；Bug Resolution Stage 4 即此技能
- **脚本**：`scripts/run-regression.sh`（分层回归集，支持 `--smoke`）

---

### 12. Release Ops（发布运维）

#### 详情介绍
发布的运维半程：从"代码通过 Feature Release"到"上线生产并验证健康"。Feature Release 答"能不能发"，这个答"怎么安全地发 + 发完怎么知道健康"。根治"部署即祈祷"。核心理念：**安全发布、验证存活、预设备备回滚**。位于 `release-ops/`，含 references（发布 runbook）和脚本。

#### 功能介绍
**8 步方法论**：
1. **发布前就绪**（Feature Release=SHIP + Regression=ACCEPTED + Impact 风险）
2. **回滚预案**（方法 + 触发阈值 + 负责人，**部署前就定好并测试**）
3. **分阶段发布策略**（特性开关 / canary / 分层 / 蓝绿；定义阶段间 hold gate）
4. **监控告警**（golden signals 仪表 + 回滚阈值告警 + on-call）
5. **部署**（按策略执行，阶段间查 gate）
6. **发布后健康验证**（延迟/流量/错误/饱和 + 业务 KPI + 冒烟关键路径）
7. **回滚决策**（超阈值即回滚，先回滚后调查）
8. **沟通与记录**（通知消费方 + changelog + 必要时复盘）

**golden signals**：延迟、流量、错误、饱和 + 业务 KPI（服务器绿但转化降也是事故）。

#### 适用场景
- 生产发布 / 灰度上线
- 制定回滚预案
- 发布后健康监控
- go-live 运维操作

#### 使用方式
- **触发**："deploy this"、"release to production"、"rollout"、"canary"、"rollback plan"、"post-deploy verification"、"go-live"、"ship to prod"
- **门禁**：RELEASED（rollout 完 + golden signals 稳 + KPI 在轨）/ ROLLED BACK
- **不适用**：不替代 Feature Release 质量门禁（它消费 SHIP 决策）；不可逆变更需额外人工签批
- **衔接**：消费 Feature Release 的 SHIP；复用 Regression Acceptance 的冒烟集；消费 Change Impact 的消费方清单 + 风险分
- **脚本**：`scripts/generate-changelog.sh`（从 conventional commits 生成 changelog）

---

### 13. Change Impact Analysis（变更影响分析）

#### 详情介绍
评估一次改动的**爆炸半径**：哪些调用方/依赖/测试/数据/配置/文档受影响，回归风险多大。全 SDLC 复用——喂给 Pre-Merge、Test Pipeline、Regression Acceptance、Release Ops。根治"改一个函数三个服务崩了"。核心理念：**改动是图，不是 diff**——影响沿依赖图传播。位于 `change-impact-analysis/`，含 references 和脚本。

#### 功能介绍
**6 步方法论**：
1. **定义改动面**（符号 + 改动类型 + 基线风险）
2. **追踪依赖图**（直接调用方/传递调用方/数据消费方/契约消费方/外部消费方）
3. **测试影响**（必须跑的 + 必须更新的）
4. **数据/配置影响**（迁移/回滚/特性开关）
5. **文档/契约影响**（API 文档/changelog/通知消费方）
6. **风险评分 0-100** + 门禁建议

**改动类型基线风险**：新增=低 / 签名扩展=低-中 / 签名修改=高 / **行为修改（静默）=最高**（编译器抓不到）/ 删除=高。

#### 适用场景
- 改动前评估影响 / 回归风险
- 合并前决定跑哪些测试
- 破坏性变更评估
- 发布回归范围界定

#### 使用方式
- **触发**："what will this change affect"、"impact analysis"、"regression risk"、"blast radius"、"what depends on this"、"breaking change risk"
- **输出**：PROCEED / PROCEED WITH FULL REGRESSION / HOLD
- **不适用**：只分析影响，不替代测试执行；外部/未知消费方需人工确认
- **衔接**：横切全流程——must-run 集喂 Pre-Merge/Test Pipeline/Regression；爆炸半径喂 Regression；消费方+风险分喂 Release Ops
- **脚本**：`scripts/trace-impact.sh`（追踪定义/直接调用方/测试/配置/文档引用 + 计数）

---

## 三、6 个组合流水线/沉淀技能

> 组合技能 = 一次触发串起多个原子技能，带质量门禁（PASS/BLOCK、SHIP/HOLD、ACCEPTED/REJECTED）。body 里显式声明"调用了哪些原子技能，不修改它们"。

---

### 14. Pre-Merge Quality Pipeline（合并前质量门）

#### 详情介绍
合并前一键跑 Review → Edge Hunt → Security 三阶段，给出 PASS/BLOCK。轻量版，只做"发现"不做修复。位于 `pre-merge-quality/`。

#### 功能介绍
**3 阶段（有序依赖）**：
1. **Code Review Checklist**：找 ≥80 置信度问题（正确性/null/逻辑/竞态/DRY/死代码）
2. **Edge Case Hunting**：找改动可能漏的边界/异常场景
3. **Security Patterns**：9 模式预筛 + OWASP 类扫改动行

**门禁**：无 Critical 问题 + 无 High 安全发现 + P0 边界有测试 → PASS。

#### 适用场景
- "这个 PR 能合并吗"
- 提交前最终检查
- 轻量质量门禁（不想跑完整 Feature Release）

#### 使用方式
- **触发**："review before merge"、"pre-merge check"、"quality gate"、"before I merge this PR"、"ready to merge"、"final check before commit"
- **范围**：只扫 `git diff` 改动文件，不扫全仓
- **不做修复**：只发现，修复是单独流程
- **衔接**：是 Feature Release 的轻量子集；SDLC Orchestrator Stage 4 调用

---

### 15. Bug Resolution Pipeline（bug 闭环修复）

#### 详情介绍
定位 → 修复 → 审查修复 → 验证回归的闭环，**杜绝"打补丁就完事"**。位于 `bug-resolution/`。

#### 功能介绍
**4 阶段闭环**：
1. **Bug Hunting 定位根因**（置信度 ≥80 才往下，找所有边界）
2. **修复根因**（最小精准，覆盖所有触发，worktree 隔离）
3. **Code Review Checklist 审查修复 DIFF**（非整文件，确保没引入新问题）
4. **Test Strategy 验证 + 回归**（跑相关测试 + 加复现测试 + 加边界测试 + 查依赖回归）

**闭环决策**：4 门禁全过 = RESOLVED；任一失败回退，上限 3 次避免死循环。

#### 适用场景
- "这个 bug 帮我彻底修了"
- 根因修复、避免复发
- 偶发/复发 bug 的闭环处理

#### 使用方式
- **触发**："fix this bug completely"、"bug resolution"、"root cause and fix"、"investigate and resolve"、"end-to-end bug fix"
- **核心规则**：绝不跳过 Stage 1（定位）；置信度 <80 不动手；Stage 3 只审 fix 的 DIFF
- **衔接**：SDLC Orchestrator Stage 5b（条件触发）

---

### 16. Test Pipeline（完整测试流水线）

#### 详情介绍
按测试金字塔依赖顺序设计并跑完整测试：策略 → 单元 → 验收 → 集成 → 边界。位于 `test-pipeline/`。

#### 功能介绍
**5 阶段（有序依赖）**：
1. **Test Strategy 定策略**（分类/选类别/优先级/覆盖率目标，用户确认后才生成）
2. **单元测试**（按 P0/P1 生成，跑 + 测覆盖）
3. **Acceptance Testing 验收**（Given/When/Then + BDD .feature）
4. **Integration Testing 集成**（依赖策略 + 契约测试 + testcontainers）
5. **Edge Case Hunting 边界**（找还漏的 + 加测试）

**门禁**：策略确认 + 单元覆盖达标 + 验收过 + 集成绿契约过 + 边界覆盖或记录。

#### 适用场景
- "完整测试这个功能"
- 补齐整套测试
- 端到端测试覆盖

#### 使用方式
- **触发**："run full tests"、"complete testing"、"test pipeline"、"test this feature end-to-end"、"comprehensive testing"
- **核心规则**：Stage 1 必先跑（绝不跳策略）；阶段失败先修再推进
- **衔接**：SDLC Orchestrator Stage 5 调用；Feature Release Stage 2-5 即此流水线

---

### 17. Feature Release Pipeline（功能发布流水线）

#### 详情介绍
开发完成 → 可上线的完整 go-live 清单，6 阶段全跑，给 SHIP/HOLD。最重量级发布前检查。位于 `feature-release/`。

#### 功能介绍
**6 阶段（有序依赖）**：
1. **Code Review Checklist**（找 ≥80 问题）
2. **Test Strategy 单元**（覆盖目标：行 ≥80% 分支 ≥70%）
3. **Acceptance Testing 验收**（业务需求验证）
4. **Integration Testing 集成**（服务接线 + 契约）
5. **Edge Case Hunting 边界**（P0 边界有测试）
6. **Security Patterns 安全**（无 Critical/High）

**门禁**：6 阶段全过 → SHIP；任一失败 → HOLD + 报阻塞阶段。

#### 适用场景
- "这个功能能上线吗"
- 发布前检查、go-live checklist
- 完整发布质量门禁

#### 使用方式
- **触发**："release a feature"、"ship this feature"、"feature launch"、"go-live checklist"、"pre-release checks"、"deliver this feature end-to-end"
- **范围**：跑功能分支全部改动（非单 diff）
- **是 Pre-Merge 的超集**（多了单元/验收/集成测试）
- **衔接**：SDLC Orchestrator Stage 4-5 的合并；Release Ops 消费其 SHIP 决策

---

### 18. SDLC Orchestrator（全流程主编排器）

#### 详情介绍
**主编排器**：一次触发把功能从原始需求一路走到生产发布。所有流水线的超集——起点是 Requirement Analysis，终点是 Release Ops。一个触发，一个 SHIP-TO-PROD 答案，无需人工跳阶段。位于 `sdlc-orchestrator/`，含 references（编排流）和脚本。

#### 功能介绍
**编排 8 阶段**：
1. **Requirement Analysis**（需求：澄清 + 验收标准前置）
2. **Design & API Design**（设计：契约 + ADR + 对抗评审）
3. **Implementation Guide**（开发：TDD + 契约驱动 + 小步提交）
4. **Pre-Merge Quality**（审核门：review + 边界 + 安全）
5. **Test Pipeline**（全测试金字塔）
5b. **Bug Resolution**（条件循环：发现缺陷时定位→修→审→验，上限 3 次）
6. **Regression Acceptance**（回归：改动有效 + 爆炸半径干净 + 验收仍成立）
7. **Release Ops**（发布：灰度 + 监控 + 健康验证 + 回滚预案）

**横切暗流**：Change Impact Analysis 在每个动代码的阶段提供 must-run 集/爆炸半径/风险分。

**SHIP-TO-PROD 决策**：7 阶段门禁全过 → SHIP TO PROD；任一失败 → HOLD + 报阻塞阶段。

#### 适用场景
- "把这个功能从需求做到上线"
- 新功能端到端交付
- spec → prod 一条龙
- 想要一个 go/no-go 总答案

#### 使用方式
- **触发**："take this from requirement to production"、"full lifecycle"、"end to end"、"ship this feature completely"、"from spec to prod"、"run the whole pipeline"
- **核心规则**：阶段有序，门禁失败先修再推进；小改动部分阶段可 N/A 但必须一句话说明理由
- **不适用**：点任务用具体技能更快（只 pre-merge 用 Pre-Merge Quality）
- **衔接**：编排所有 13 个原子技能 + 4 个流水线；是终极入口
- **脚本**：`scripts/pipeline-checklist.sh`（打印 8 阶段可跟踪清单）

---

### 19. Postmortem & Tech Debt（复盘与技术债）

#### 详情介绍
事后沉淀知识：(A) 事故后**无指责复盘**让同类失败不再复发；(B) **技术债登记**让债务被跟踪、定优先级、刻意偿还而非静默累积。SDLC 的收口闭环——没有它，bug 修了但教训丢了。核心理念：**系统化学习，刻意跟踪债务；无指责 = 修系统不修人**。位于 `postmortem-tech-debt/`，含 references 和脚本。

#### 功能介绍
**Part A 无指责复盘**（7 步）：
1. 时间线（事实，时间戳，无解读）
2. 影响（用户/业务爆炸半径）
3. 根因（5 Whys，追到系统级而非个人——"人为错误"是症状不是根因）
4. 促成因素 / 做对了什么 / 行动项（有人、有期、映射到哪个技能阶段本可拦住）
5. 教训一句话

**Part B 技术债登记**：每笔债 = ID / 位置 / 类型(代码/测试/设计/文档/依赖/架构) / 严重度 / 利息(不还的代价) / 本金(还的工时) / 触发偿还时机 / 状态。

**偿还优先级**（评分 = 利息 × 触近度 × 关键度）：≥7 现在还 / 4-6 排进迭代 / ≤3 择机还。

**闭环反馈**：每条行动项/债务映射回技能阶段（"没测覆盖"→Test Strategy），让登记表成为**技能改进待办**。

#### 适用场景
- 生产事故/回滚后复盘
- bug 到达用户后复盘
- 累积的技术债盘点与排期
- 决定"该不该现在重构这个"

#### 使用方式
- **触发**："write a postmortem"、"incident retrospective"、"5 whys"、"track tech debt"、"log technical debt"、"prioritize tech debt"、"code smell inventory"、"should we refactor this"
- **无指责硬规则**：行动项必须改系统而非改人；用 5 Whys 追到系统级
- **不适用**：不替代 Bug Hunting 代码层根因定位（复用其方法论）；债务严重度需人工评估（脚本只扫标记）
- **衔接**：复用 Bug Hunting 根因方法论 + Change Impact 爆炸半径；行动项反哺各技能阶段
- **脚本**：`scripts/scan-tech-debt.sh`（扫 TODO/FIXME/HACK/XXX/WORKAROUND 生成债登记草稿，按标记和文件分组计数）

---

# 第七部分：技能全景与生命周期映射

```
需求──→设计──→开发──→审核──→测试──→bug修复──→回归验收──→合并/上线──→发布运维──→复盘
 #8    #9   #10    #1   #2-5    #6       #11      #14/#17     #12        #19
                              #15               #16
                    │                                              ↑
            #18 SDLC Orchestrator（主编排，一次触发走全程）
                    │
            #13 Change Impact（横切暗流，全流程共享爆炸半径）

#7 Security / #5 Edge：横切于审核、测试、发布各阶段
```

| 类别 | 技能 | 环节 |
|------|------|------|
| **原子测试/质量（7）** | #1 Code Review / #2 Test Strategy / #3 Acceptance / #4 Integration / #5 Edge / #6 Bug Hunting / #7 Security | 审核+测试+bug+安全 |
| **生命周期扩展（6）** | #8 Requirement / #9 Design / #10 Implementation / #11 Regression / #12 Release Ops / #13 Change Impact | 需求→开发→上线→横切 |
| **组合/沉淀（6）** | #14 Pre-Merge / #15 Bug Resolution / #16 Test Pipeline / #17 Feature Release / #18 SDLC Orchestrator / #19 Postmortem & Tech Debt | 门禁+编排+沉淀 |

---

# 第八部分：按场景速查表

| 你正在做什么 / 想要什么 | 用这个技能 |
|------------------------|-----------|
| 拆解需求 / 澄清模糊 / 验收标准前置 | #8 Requirement Analysis |
| 设计接口 / 数据模型 / 技术方案评审 | #9 Design & API Design |
| 实现新功能 / TDD 开发循环 | #10 Implementation Guide |
| 评估改动影响范围 / 回归风险 | #13 Change Impact Analysis |
| review 代码 | #1 Code Review Checklist |
| 写单元测试 / 补覆盖率 | #2 Test Strategy |
| 验证业务需求 / 写功能测试 | #3 Acceptance Testing |
| 测服务间交互 | #4 Integration Testing |
| 找漏测的边界 | #5 Edge Case Hunting |
| 修 bug（尤其偶发/复发的） | #6 Bug Hunting |
| 涉及用户输入/认证/金钱/外部数据 | #7 Security Patterns |
| 验证改动未破坏既有行为 / 修完回归确认 | #11 Regression Acceptance |
| 合并前质量门禁（轻量） | #14 Pre-Merge Quality Pipeline |
| bug 彻底闭环修复 | #15 Bug Resolution Pipeline |
| 完整测试流水线 | #16 Test Pipeline |
| 功能发布 go-live 清单 | #17 Feature Release Pipeline |
| 生产发布 / 灰度 / 回滚 / 发布后验证 | #12 Release Ops |
| 从需求一路做到上线（端到端） | #18 SDLC Orchestrator |
| 事故复盘 / 5 Whys / 技术债登记排期 | #19 Postmortem & Tech Debt |

---

# 第九部分：安装与验证

## 安装方式

### 方式 A：软链接（推荐，单一真相源）
项目级——在该项目根目录下执行：
```bash
cd <项目根>
mkdir -p .claude
ln -s ../../skillforge/skills .claude/skills
```
或全局（所有项目都能用）：
```bash
cd ~/.claude
ln -s skillforge/skills skills-skillforge
```

### 方式 B：直接复制（Windows 最省事，推荐全局）
```bash
# 全局安装（所有项目可用）
mkdir -p ~/.claude/skills
cp -r skillforge/skills/* ~/.claude/skills/

# 或只装到当前项目
mkdir -p .claude/skills
cp -r skillforge/skills/* .claude/skills/
```

### 方式 C：做成插件（适合团队分发）
放到 `skillforge/plugins/<plugin名>/skills/` 下，通过 `~/.claude/plugins/` 或 marketplace 安装。

## 安装后怎么用

**重启 Claude Code**（或它会热重载发现新技能）。然后三种触发方式：

| 方式 | 操作 | 例子 |
|------|------|------|
| 自然语言（最常用） | 直接说需求，自动激活 | "这个接口偶发 500，帮我彻底修了" → 自动走 `bug-resolution` 流水线 |
| 斜杠命令 | 输入 `/技能名` | `/bug-hunting` |
| 组合技能内部引用 | 触发一次，串起多个 | "上线前检查" → `pre-merge-quality` 自动调用 Code Review → Edge Case → Security |

## 验证安装成功

1. Claude Code 里输入 `/`，看列表里有没有各技能
2. 说"帮我查下安全风险" → 看是否激活 Security Patterns
3. 说"上线前检查" → 看是否激活 Pre-Merge Quality
4. 自然语言试触发：
   - "帮我拆解这个需求，理清验收标准" → #8 Requirement Analysis
   - "设计一下这个接口的契约" → #9 Design & API Design
   - "改了这个方法会影响哪些地方" → #13 Change Impact Analysis
   - "把这个功能从需求做到上线" → #18 SDLC Orchestrator

## 机制速记

- 平时只常驻每个技能的 `name+description`（约100字/个，19个才~1.9k字，**不拖慢**）
- 你说话时 Claude 用语义判断该用哪个 → 才加载 SKILL.md 正文 → 需要时再 Read references / 跑 scripts
- 改了 SKILL.md **热重载**，不用重启

## 文件统计

- **19 个 SKILL.md** + **17 个 references** + **13 个 scripts**
- 全部脚本通过 `bash -n` 语法自检
- 每个 SKILL.md body <2k 字，三级渐进加载，平时只常驻 ~100 字/技能

## 19 个技能目录清单

```
skillforge/skills/
├── acceptance-testing/
├── bug-hunting/
├── bug-resolution/
├── change-impact-analysis/
├── code-review-checklist/
├── design-api-design/
├── edge-case-hunting/
├── feature-release/
├── implementation-guide/
├── integration-testing/
├── postmortem-tech-debt/
├── pre-merge-quality/
├── regression-acceptance/
├── release-ops/
├── requirement-analysis/
├── sdlc-orchestrator/
├── security-patterns/
├── test-pipeline/
└── test-strategy/
```

---

*本文档为 SkillForge 技能库全量内容导出，不删减。19 个技能覆盖 AI 编程完整生命周期（需求→设计→开发→审核→测试→bug修复→回归→上线→发布运维→复盘），每个都是可执行方法论 + 自动化脚本。从需求到复盘，开发人员全程提效。*
