# SkillForge 技能库 · SKILL.md 正文合并版（中英双语，含使用示例）

> 本文档合并全部 19 个技能的 `SKILL.md` 正文——即 Claude Code 匹配触发后**实际加载执行**的内容（Tier 1 元数据 + Tier 2 方法论 body）。
>
> **双语格式**：每个技能保留英文原版 SKILL.md（可直接复制到 `~/.claude/skills/<name>/SKILL.md` 给 Claude 加载），并附**中文解读**方便阅读理解；使用示例为中文。
>
> 这是"给 Claude 加载用 + 给人读懂"的双重版本。深度资料在 `references/*.md`（Tier 3），自动化脚本在 `scripts/*.sh`——本文不重复，只收录 SKILL.md 正文。

---

## 目录

### 一、7 个原子测试/质量技能
1. [Code Review Checklist 代码审核](#1-code-review-checklist-代码审核)
2. [Test Strategy 测试策略](#2-test-strategy-测试策略)
3. [Acceptance Testing 验收测试](#3-acceptance-testing-验收测试)
4. [Integration Testing 集成测试](#4-integration-testing-集成测试)
5. [Edge Case Hunting 边界猎杀](#5-edge-case-hunting-边界猎杀)
6. [Bug Hunting bug 追踪](#6-bug-hunting-bug-追踪)
7. [Security Patterns 安全审查](#7-security-patterns-安全审查)

### 二、6 个生命周期扩展技能
8. [Requirement Analysis 需求分析](#8-requirement-analysis-需求分析)
9. [Design & API Design 设计/接口设计](#9-design--api-design-设计接口设计)
10. [Implementation Guide 开发实现](#10-implementation-guide-开发实现)
11. [Regression Acceptance 回归验收](#11-regression-acceptance-回归验收)
12. [Release Ops 发布运维](#12-release-ops-发布运维)
13. [Change Impact Analysis 变更影响分析](#13-change-impact-analysis-变更影响分析)

### 三、6 个组合流水线/沉淀技能
14. [Pre-Merge Quality Pipeline 合并前质量门](#14-pre-merge-quality-pipeline-合并前质量门)
15. [Bug Resolution Pipeline bug 闭环修复](#15-bug-resolution-pipeline-bug-闭环修复)
16. [Test Pipeline 完整测试流水线](#16-test-pipeline-完整测试流水线)
17. [Feature Release Pipeline 功能发布流水线](#17-feature-release-pipeline-功能发布流水线)
18. [SDLC Orchestrator 全流程主编排器](#18-sdlc-orchestrator-全流程主编排器)
19. [Postmortem & Tech Debt 复盘与技术债](#19-postmortem--tech-debt-复盘与技术债)

---

# 一、7 个原子测试/质量技能

---

## 1. Code Review Checklist 代码审核

### ① SKILL.md 正文（英文原版，可直接加载）

```markdown
---
name: Code Review Checklist
description: This skill should be used when the user asks to "review my code", "code review", "check this PR", "audit this code", "find issues", "quality check", or mentions reviewing changes, pull request review, code quality assessment, or reviewing a diff.
version: 0.1.0
---

# Code Review Checklist Skill

Systematic code review using proven quality patterns. Goal: high-signal findings only — false positives erode trust.

## Five Quality Patterns

### 1. Adversarial Verification (single-vote)
Spawn independent skeptics, each trying to **refute** a finding. Kill if majority refutes.
- Default to `refuted=true` if uncertain
- Prevents plausible-but-wrong findings surviving
- Use for: bug claims that need confirmation

### 2. Perspective-Diverse Verification
Different lenses catch failure modes redundancy cannot:
- **Correctness lens**: does it produce right results?
- **Security lens**: injection, auth, data exposure?
- **Performance lens**: complexity, memory, latency?
- **Reproducibility lens**: does it reliably trigger?
- Use for: findings that can fail in multiple ways

### 3. Judge Panel (for wide solution spaces)
Generate N independent approaches, score each, synthesize winner + graft best ideas from runners-up.
- Use for: architectural decisions, design choices
- Better than single-attempt iteration when solution space is wide

### 4. Loop-Until-Dry (unknown-size discovery)
Keep hunting until K consecutive rounds find nothing new.
- Track `seen` set, dedup before re-verifying
- Use for: exhaustive bug/issue discovery

### 5. Completeness Critic
A final pass asking: **what's missing?**
- A modality not run?
- A claim unverified?
- A source unread?
- Use as the last stage of any thorough review

## Review Dimensions

### Correctness
- [ ] Logic errors, wrong conditions, off-by-one
- [ ] Null/undefined handling
- [ ] Error paths covered
- [ ] Edge cases handled
- [ ] Race conditions / concurrency issues

### Security
- [ ] Input validation (injection prevention)
- [ ] Auth/authz checks
- [ ] Sensitive data handling (no secrets in logs)
- [ ] Dangerous operations guarded

### Quality
- [ ] DRY — duplicated logic?
- [ ] Single responsibility
- [ ] Clear naming, readable
- [ ] No dead code
- [ ] Reasonable complexity

### Conventions
- [ ] Follows project style (check CLAUDE.md / linting config)
- [ ] Naming conventions consistent
- [ ] File organization matches project

### Tests
- [ ] New behavior tested?
- [ ] Edge cases tested?
- [ ] Error paths tested?
- [ ] Tests meaningful (not just "no exception")?

## Confidence Scoring

Rate each finding 0-100, **only report ≥80**:
- **0**: false positive or pre-existing
- **25**: might be real, might not be
- **50**: real issue, but minor / nitpick
- **75**: highly confident, will hit in practice
- **100**: absolutely certain, confirmed via evidence

**Only flag issues you can validate from the diff alone** — don't speculate about context you can't see.

## Output Format

For each high-confidence finding:
- **Severity**: Critical / Major / Minor
- **Location**: `file:line`
- **Issue**: what's wrong
- **Why it matters**: concrete impact
- **Fix**: specific suggested change

For detailed pattern walkthroughs and anti-patterns to avoid, consult **`references/review-patterns.md`**.
```

### ② 中文解读（便于理解）

**核心目标**：用经过验证的模式做**高信号**审查——只报置信度 ≥80 的问题，杜绝假阳性侵蚀信任。

**5 种质量模式**：
1. **对抗式验证（单票制）**：派多个独立"怀疑者"试图推翻每个发现，多数推翻即否决；不确定时默认推翻——过滤"看起来对其实错"的发现
2. **多视角验证**：4 个不同镜头抓冗余抓不到的失败模式——正确性/安全/性能/可复现
3. **评委团**：适合方案空间大的决策——生成 N 个独立方案，评分后合成胜者 + 嫁接次优优点
4. **循环到枯竭**：持续审查直到连续 K 轮无新发现，用 seen 集合去重
5. **完整性批判**：最后一道"还漏了什么"

**5 个审查维度**：正确性（逻辑错误/null/错误路径/边界/竞态）/ 安全（注入/认证授权/敏感数据/危险操作）/ 质量（DRY/单一职责/命名/死代码/复杂度）/ 规范（项目风格/命名一致/文件组织）/ 测试（新行为/边界/错误路径/测试是否有意义）

**置信度评分**（0-100，**只报 ≥80**）：0 假阳性 / 25 可能可能不是 / 50 真但次要 / 75 高置信实战会中 / 100 已确认。只标记能从 diff 验证的问题，不臆测看不见的上下文。

**输出**：每条发现含 严重度(Critical/Major/Minor) / 位置 file:line / 问题 / 为何重要 / 修复建议。

### ③ 使用示例

**触发**：用户说"帮我 review 一下这个 PR"或 `/code-review-checklist`

**执行流程**：
1. 读取 diff 改动文件
2. 按 5 维度审查（正确性/安全/质量/规范/测试）
3. 对每个发现用对抗式验证（派怀疑者试图推翻）
4. 只保留置信度 ≥80 的发现
5. 输出高信号清单

**示例输出**：
```
## Code Review Findings (置信度 ≥80)

### [Critical] 空指针未处理
- 位置: payment/refund.go:42
- 问题: refundAmount 未判空即用于计算
- 影响: 退款金额为 null 时崩溃，影响所有退款流程
- 建议: 加 `if refundAmount == nil { return ErrInvalidAmount }`

### [Major] SQL 拼接注入风险
- 位置: order/query.go:88
- 问题: query 字符串拼接用户输入 orderID
- 影响: SQL 注入，可读取任意表
- 建议: 改用参数化查询 `db.Query(ctx, "... WHERE id = $1", orderID)`

审查通过项: 命名规范、DRY、错误路径覆盖
未报告: 3 个 <80 置信度发现已过滤（避免误报）
```

---

## 2. Test Strategy 测试策略

### ① SKILL.md 正文（英文原版，可直接加载）

```markdown
---
name: Test Strategy
description: This skill should be used when the user asks to "write tests", "add test coverage", "how to test this", "generate unit tests", "test strategy", "coverage", "what tests should I write", or mentions testing methodology, test planning, TDD, or testing approach.
version: 0.1.0
---

# Test Strategy Skill

Design a testing approach before writing tests. Strategy ensures comprehensive coverage; writing tests without strategy leads to gaps.

## Methodology

### Step 1: Target Analysis
- Identify all public interfaces, functions, classes
- Classify by type: pure logic / stateful / async / IO-bound
- Map input/output domains for each function
- Identify dependencies and integration points

### Step 2: Category Selection (per target)
- **Unit tests**: pure logic, stateless functions, utility methods
- **Integration tests**: multi-component interactions, API calls, database
- **Property tests**: mathematical invariants, roundtrip properties
- **Edge case tests**: boundary values, empty inputs, extreme values
- **Error path tests**: exception handling, failure modes, recovery

### Step 3: Priority Assignment
- **P0**: critical paths (must never break, user-facing, data integrity)
- **P1**: common scenarios (normal usage flows, typical inputs)
- **P2**: edge cases (boundary values, unusual inputs, error conditions)
- **P3**: defensive tests (regression prevention, compatibility, performance)

### Step 4: Coverage Targets
- Line coverage: ≥80% for P0/P1, ≥60% for P2
- Branch coverage: ≥70% for decision points
- Path coverage: all critical execution paths covered
- **Don't chase 100%**: last 10-20% costs exponentially more effort

## Pattern Library & Coverage Tools

For full test pattern catalog (unit/integration/property/e2e, happy/error/boundary patterns), consult **`references/test-patterns.md`**.
For coverage improvement strategies and language-specific coverage tools, consult **`references/coverage-strategies.md`**.
For automated test execution and coverage analysis, use **`scripts/run-tests.sh`** and **`scripts/analyze-coverage.sh`**.

## Output Guidelines

- Always specify test file location and naming convention
- Include priority levels (P0-P3) for each suggested test
- Provide concrete test scenarios, not vague "test this"
- Reference explicit coverage targets
- Recommend a category per target before listing scenarios
```

### ② 中文解读

**核心理念**：写测试前先设计策略，确保覆盖全面；无策略地写测试会有缺口。

**4 步方法论**：
1. **目标分析**：识别公开接口/函数/类，按类型分类（纯函数/有状态/异步/IO），映射输入输出域，识别依赖和集成点
2. **类别选择**（每目标）：单元测试（纯逻辑）/ 集成测试（多组件交互）/ 属性测试（数学不变量）/ 边界测试（边界值空输入极值）/ 错误路径测试（异常处理失败恢复）
3. **优先级**：P0 关键路径（绝不能坏/用户面/数据完整性）/ P1 常见场景 / P2 边界错误 / P3 防御性（回归预防/兼容/性能）
4. **覆盖率目标**：行覆盖 P0/P1≥80%、P2≥60%；分支≥70%；关键路径全覆盖；**不追 100%**（最后 10-20% 成本指数级）

**输出要求**：指定测试文件位置和命名规范、含优先级、提供具体场景（非"测这个"）、引用明确覆盖率目标、列场景前先给类别。

### ③ 使用示例

**触发**：用户说"这个新模块该怎么测"或"帮我补测试覆盖率"

**执行流程**：分析目标 → 选类别 → 分优先级 → 设覆盖率目标

**示例输出**：
```
## Test Strategy — order-service 模块

### 目标分析
- OrderService.create(): 有状态, 依赖 DB
- OrderService.calculateTotal(): 纯函数
- 输入域: 订单项 0-N 个, 金额 0.01-999999

### 类别 + 优先级
| 目标 | 类别 | 优先级 | 覆盖率目标 |
|------|------|--------|-----------|
| create() 空购物车 | 边界 | P0 | 行≥80% |
| create() 正常下单 | 单元 | P0 | 分支≥70% |
| calculateTotal() 多项折扣 | 属性 | P1 | — |
| create() DB 超时 | 错误路径 | P1 | — |

### 不追 100%
最后 20% (防御性 P3) 成本指数级，暂不覆盖，记录为已知缺口。
```

**脚本**：`bash scripts/run-tests.sh` 自动识别项目类型跑测试；`bash scripts/analyze-coverage.sh` 分析覆盖率。

---

## 3. Acceptance Testing 验收测试

### ① SKILL.md 正文（英文原版，可直接加载）

```markdown
---
name: Acceptance Testing
description: This skill should be used when the user asks to "write acceptance tests", "verify business requirements", "acceptance criteria", "BDD", "Gherkin", "user story testing", "functional testing", "does this meet requirements", or needs to validate software against business needs, product requirements, or user stories.
version: 0.1.0
---

# Acceptance Testing Skill

Validate software against business requirements. Distinct from technical tests (unit/integration), acceptance tests verify the software does what the **business actually needs**.

## Core Principle: Business-Driven

Acceptance tests are defined by **business behavior**, not implementation. They:
- Are written in business language (not code jargon)
- Map directly to user stories / requirements
- Answer: "Does this do what the customer needs?"
- Serve as living specification (if the test passes, the requirement is met)

## Methodology

### Step 1: Extract Acceptance Criteria
From each requirement / user story, derive acceptance criteria:
- **Given** some precondition
- **When** an action happens
- **Then** this outcome should occur

Each criterion = one acceptance test.

### Step 2: Define User Stories
\```
As a <role>
I want <capability>
So that <business value>
\```
- One story may have multiple acceptance criteria
- Each story maps to a set of acceptance tests

### Step 3: Choose Format
- **BDD (Behavior-Driven Development)**: Given/When/Then in natural language (Cucumber, Behave, SpecFlow)
- **Specification by Example**: concrete examples as the spec
- **Checklist**: simpler acceptance criteria as a checklist
- **Example Mapping**: examples + questions + rules per story

### Step 4: Map Business Flows
Identify end-to-end business processes (not single functions):
- Order → Pay → Ship → Refund
- Register → Verify email → Login → Onboard
- Cart → Checkout → Payment → Confirmation

## BDD / Gherkin Pattern

\```gherkin
Feature: Payment Refund
  As a customer
  I want to refund an order
  So that I get my money back when unsatisfied

  Scenario: Full refund within 30 days
    Given an order was placed 20 days ago
    And the order was fully paid
    When the customer requests a full refund
    Then the refund amount equals the order total
    And the order status becomes "refunded"
    And the customer receives a confirmation email

  Scenario: Refund after 30 days rejected
    Given an order was placed 45 days ago
    When the customer requests a refund
    Then the request is rejected
    And an error "refund period expired" is shown
\```

## Common Pitfalls
- ❌ Testing implementation not behavior ("verify function returns true" vs "customer can log in")
- ❌ Acceptance criteria too vague ("works correctly") → make them concrete & testable
- ❌ Coupling tests to UI → brittle, breaks on redesign
- ❌ No business input → developers guess what customer needs

## Resources

For full BDD framework guides and example-mapping templates, consult **`references/bdd-templates.md`**.

## Output Guidelines
- Map each test to a business requirement / user story
- Use Given/When/Then in business language
- Cover happy path + business-relevant error paths
- Make criteria concrete and testable (no "works correctly")
```

### ② 中文解读

**核心理念**：验证软件是否满足**业务需求**——做的是客户真正需要的事，而非代码层面"能跑通"。区别于技术测试（单元/集成）。

**核心原则：业务驱动**：用业务语言（非代码黑话）写；直接映射用户故事/需求；回答"这满足业务需求吗"；作为活规范（测试通过=需求满足）。

**4 步方法论**：
1. **提取验收标准**：从需求/用户故事派生 Given（前置）/When（动作）/Then（结果），每条标准=一个验收测试
2. **定义用户故事**：As a 角色 / I want 能力 / So that 业务价值；一故事可有多条验收标准
3. **选格式**：BDD（Given/When/Then 自然语言，用 Cucumber 等）/ Spec-by-Example（具体例子即规范）/ Checklist（简单核对）/ Example Mapping（例子+问题+规则）
4. **映射业务流程**：识别端到端业务过程（下单→支付→发货→退款；注册→验证邮箱→登录→入驻）

**BDD/Gherkin 模式**：用自然语言写场景，见英文原版示例。

**常见坑**：测实现而非行为（"验证函数返回 true" vs "客户能登录"）/ 验收标准太模糊（"正常工作"→要具体可测）/ 耦合 UI（脆弱，改版即坏）/ 无业务输入（开发猜客户需求）。

**输出要求**：每测试映射业务需求/用户故事、用业务语言 Given/When/Then、覆盖成功路径+业务相关错误路径、标准具体可测（不要"正常工作"）。

### ③ 使用示例

**触发**：用户说"写一下退款的验收测试"或"这功能满足业务需求吗"

**示例输出**（见英文原版 Gherkin 场景），覆盖：30天内全额退款、超期拒绝、部分退款三个场景。

---

## 4. Integration Testing 集成测试

### ① SKILL.md 正文（英文原版，可直接加载）

```markdown
---
name: Integration Testing
description: This skill should be used when the user asks to "write integration tests", "test service interaction", "integration test", "contract testing", "mock strategy", "test environment", "testcontainers", "multi-service test", "API contract", or mentions testing between services, modules, databases, or external dependencies.
version: 0.1.0
---

# Integration Testing Skill

Integration testing methodology for multi-component interactions. Distinct from unit tests (which test isolated logic), integration tests verify components work together correctly.

## Core Distinction: Unit vs Integration vs E2E

| Level | Scope | Speed | What it verifies |
|-------|-------|-------|-----------------|
| **Unit** | single function/module | fast (ms) | isolated logic correctness |
| **Integration** | 2+ components together | medium (100ms-s) | component interaction, contracts |
| **E2E** | full user journey through system | slow (s-min) | business outcome |

## Methodology

### Step 1: Identify Integration Points
- Service-to-service calls (REST/gRPC/GraphQL)
- Database interactions (CRUD, transactions, migrations)
- Message queue producers/consumers
- External API dependencies
- Shared state (cache, filesystem)

### Step 2: Choose Test Boundary
- **Narrow integration**: one component + its direct deps (e.g., service + DB)
- **Broad integration**: multiple services together (e.g., order + payment + inventory)
- **Start narrow, broaden as confidence grows** — narrow tests are cheaper and faster

### Step 3: Dependency Strategy
Decide per dependency (see `references/dependency-strategies.md` for detail):
- **Real**: use real DB/queue when feasible (more realistic, catches integration bugs)
- **Mock**: stub external APIs you don't control (deterministic, fast)
- **Fake**: lightweight in-memory implementation (e.g., in-memory DB)
- **Record/Replay**: capture real responses, replay (VCR-style)

## Key Patterns

### Contract Testing (Consumer-Driven Contracts)
- **Producer** publishes its API contract (schema/OpenAPI)
- **Consumer** writes tests against the contract (Pact)
- Verify producer still satisfies consumer expectations
- Catches breaking changes before deploy

### Test Environment
- **Testcontainers**: spin up real DB/queue in Docker per test
- **docker-compose**: multi-service local environment
- **Database isolation**: transaction rollback / clean slate per test
- **Fixture management**: seed known data before, clean after

## Common Pitfalls
- ❌ Over-mocking (mock everything → tests pass but production breaks)
- ❌ Shared state between tests (flaky, order-dependent)
- ❌ Real external calls without timeout/retry (slow, flaky)
- ❌ No cleanup → state pollution → flaky failures

## Resources

For detailed mock/fake/stub decision guide and examples, consult **`references/dependency-strategies.md`**.
For automated multi-service test setup, use **`scripts/setup-test-env.sh`**.

## Output Guidelines
- Specify test boundary (narrow vs broad) and what components are involved
- Recommend dependency strategy per component (real/mock/fake)
- Address environment setup, isolation, and cleanup
- Flag flakiness risks (timing, shared state, external calls)
```

### ② 中文解读

**核心理念**：多组件交互的集成测试——验证组件**协同工作**正确，区别于单元测试（隔离逻辑）。

**三级区分**：单元（单函数，毫秒，隔离逻辑正确性）/ 集成（2+组件，百毫秒-秒，组件交互+契约）/ E2E（全用户旅程，秒-分，业务结果）。

**3 步方法论**：
1. **识别集成点**：服务间调用（REST/gRPC/GraphQL）/ 数据库交互 / 消息队列 / 外部 API / 共享状态
2. **选测试边界**：窄集成（一组件+直接依赖）起步，信心增长后扩到宽集成（多服务）；从窄开始更便宜更快
3. **依赖策略决策**（每依赖选）：Real（真实 DB/队列，更真实抓集成 bug）/ Mock（stub 不可控外部 API，确定快）/ Fake（轻量内存实现）/ Record-Replay（录制真实响应回放，VCR 式）

**关键模式**：
- **契约测试（消费方驱动契约）**：生产者发布 API 契约（OpenAPI），消费方对着契约写测试（Pact），CI 验证生产者仍满足消费方期望——部署前抓破坏性变更
- **测试环境**：Testcontainers（Docker 起真实 DB/队列）/ docker-compose（多服务本地环境）/ 数据库隔离（事务回滚每测试干净）/ Fixture 管理（种数据前清理后）

**常见坑**：过度 mock（全 mock → 测试过但生产崩）/ 测试间共享状态（flaky 顺序依赖）/ 真实外部调用无超时重试（慢 flaky）/ 无清理（状态污染 flaky）。

**输出要求**：指定测试边界（窄/宽）和涉及组件、每组件推荐依赖策略、处理环境搭建隔离清理、标记 flaky 风险。

### ③ 使用示例

**触发**：用户说"测一下订单和支付服务的交互"或"该用 mock 还是真实 DB"

**示例输出**：
```
## Integration Testing — 订单+支付+库存

### 测试边界: 宽集成（3 服务联调）
### 依赖策略
| 依赖 | 策略 | 原因 |
|------|------|------|
| 自有 DB | Real (testcontainers) | 抓 schema/事务 bug |
| 支付网关 | Mock | 不可控, 需确定性 |
| 库存服务 | Real | 自有服务, 验真实交互 |

### 契约测试
- 支付服务发布 OpenAPI → 订单服务消费方写 Pact 测试
- CI 验证契约, 破坏性变更部署前失败

### Flaky 风险
- 支付 Mock 需设超时; 测试间清理 DB 状态避免污染
```

**脚本**：`bash scripts/setup-test-env.sh` 搭建多服务测试环境。

---

## 5. Edge Case Hunting 边界猎杀

### ① SKILL.md 正文（英文原版，可直接加载）

```markdown
---
name: Edge Case Hunting
description: This skill should be used when the user asks to "find edge cases", "check boundary conditions", "what could go wrong", "find missing test scenarios", "hunt for corner cases", "stress test", "race conditions", or needs to identify testing gaps and unusual scenarios in code.
version: 0.1.0
---

# Edge Case Hunting Skill

Find hidden boundary conditions, race conditions, and scenarios that tests commonly miss. Be thorough, be skeptical, and never let an unusual scenario slip through.

## Hunting Process

### 1. Boundary Analysis
- **Zero/empty/null/undefined/None**: the most common edge case
- **Maximum/minimum values**: integer bounds, array sizes, string lengths
- **Negative numbers**: where applicable (indices, amounts)
- **Overflow/underflow**: exceeding type bounds
- **Off-by-one**: boundary ± 1
- **Unicode/special characters**: encoding, combining chars, RTL, emoji
- **Very large inputs**: stack overflow, OOM, timeout

### 2. State Transition Edge Cases
- **Before/after transitions**: state at transition boundaries
- **Concurrent state modifications**: two writers racing
- **Interrupted transitions**: partial state (crash mid-operation)
- **Circular state dependencies**: state referencing itself
- **Re-entrant calls**: operation invoked during its own execution

### 3. Environmental Conditions
- **Timing**: delays, timeouts, race conditions, clock skew
- **Scale**: very large inputs, many concurrent requests, deep recursion
- **Locale**: different regions, encodings, timezones, number formats
- **Platform**: OS differences, file system quirks, endianness
- **Network**: partition, latency, packet loss, duplicate packets
- **Resource limits**: disk full, out of memory, too many open files

### 4. Hidden Assumptions
- Assumptions about input **format/structure** (JSON shape, encoding)
- Assumptions about external service **behavior** (always responds, never null)
- Assumptions about **ordering/sequence** (messages arrive in order)
- Assumptions about **resource availability** (memory, disk, connections)
- Assumptions about **concurrency** (single-threaded access)

### 5. Cross-cutting Concerns
- **Security**: injection, XSS, CSRF, SSRF edge cases
- **Performance**: load edge cases, resource exhaustion, algorithmic complexity attacks
- **Compatibility**: version differences, backward compatibility, schema evolution

## Output Format

For each edge case found, provide:
- **Scenario**: what unusual input/condition
- **Current Coverage**: is it tested? (Yes/No/Partial)
- **Impact**: what would happen if it occurs (crash / wrong result / data loss / DoS)
- **Test Suggestion**: specific test to add
- **Priority**: P0 (crash/data loss) / P1 (wrong behavior) / P2 (minor)

## Pattern Reference

For the full checklist of edge case categories with examples, consult **`references/edge-case-checklist.md`**.
```

### ② 中文解读

**核心理念**：系统性找出测试和代码遗漏的边界、异常、隐藏场景——上线后出 bug 的最大来源。要彻底、要怀疑、不让异常场景漏过。

**5 大类边界**：
1. **边界分析**：0/空/null（最常见）/ 最大最小值 / 负数 / 溢出下溢 / off-by-one / Unicode 特殊字符 / 超大输入（栈溢出/OOM/超时）
2. **状态转换边界**：转换前后 / 并发修改（两写者竞争）/ 中断转换（部分状态，操作中崩溃）/ 循环依赖 / 重入调用
3. **环境条件**：时序（延迟/超时/竞态/时钟偏差）/ 规模（超大输入/高并发/深递归）/ 本地化（地区/编码/时区/数字格式）/ 平台（OS 差异/文件系统/字节序）/ 网络（分区/延迟/丢包/重复包）/ 资源限制（磁盘满/OOM/文件句柄）
4. **隐藏假设**（最隐蔽）：假设输入格式结构 / 假设外部服务总响应不返回 null / 假设顺序 / 假设资源可用 / 假设单线程
5. **横切关注**：安全（注入/XSS/CSRF/SSRF 边界）/ 性能（负载/资源耗尽/算法复杂度攻击）/ 兼容性（版本/向后兼容/schema 演进）

**输出**：每边界场景含 场景 / 当前覆盖(是/否/部分) / 影响(崩溃/错结果/数据丢失/DoS) / 建议测试 / 优先级(P0 崩溃数据丢失 / P1 错行为 / P2 次要)。

### ③ 使用示例

**触发**：用户说"还有什么可能出问题"或"查下漏测的边界"

**示例输出**：
```
## Edge Cases Found — 退款接口

| 场景 | 已测? | 影响 | 优先级 |
|------|------|------|--------|
| 退款金额 = 0 | No | 空指针崩溃 | P0 |
| 退款金额 = 订单总额 | Partial | 边界计算 | P1 |
| 并发退款同一订单 | No | 重复退款(资金损失) | P0 |
| Unicode 用户名退款 | No | 编码错误 | P2 |
| 支付网关超时后重试 | No | 重复扣款 | P0 |

### 建议新增测试
- P0: 并发退款用分布式锁/幂等键防重复
- P0: 金额=0 提前校验返回 ErrInvalidAmount
```

---

## 6. Bug Hunting bug 追踪

### ① SKILL.md 正文（英文原版，可直接加载）

```markdown
---
name: Bug Hunting
description: This skill should be used when the user asks to "fix a bug", "debug an error", "trace a crash", "find root cause", "why does this fail", "null pointer", "race condition", "memory leak", or mentions debugging, error tracing, exception handling, or unexpected behavior in code.
version: 0.1.0
---

# Bug Hunting Skill

Systematic bug hunting methodology: reproduce → trace → root-cause → fix → verify.

## Methodology

### Step 1: Reproduce
- Obtain exact error message or stack trace
- Identify reproduction conditions (environment, inputs, state, timing)
- Confirm reproducibility — one-time flukes need different handling

### Step 2: Trace (reverse call chain)
- Start from the **error manifestation point** (file:line)
- Follow call chain **backward** to origin
- Trace the **data flow** that creates the problematic state
- Map **all** code paths that could trigger the same error

### Step 3: Root Cause (not symptom)
- Ask: what **invariant** is broken? what **assumption** is violated?
- Assess confidence 0-100:
  - 0 = speculative, no evidence
  - 50 = possible but unverified
  - 80 = strong evidence from code
  - 100 = can demonstrate exact reproduction
- Find **ALL** edge cases and hidden triggers — fixing only the symptom guarantees recurrence

### Step 4: Fix the root cause
- Fix the fundamental reason, not the symptom
- Ensure the fix addresses **all** identified triggers
- Keep it minimal and targeted (no over-engineering)

### Step 5: Verify
- Run existing tests to confirm no regressions
- Verify the fix handles all edge cases
- Check alternative trigger paths are also addressed

## Bug Pattern Catalog

For the full 30+ pattern catalog (null/undefined, race conditions, memory issues, logic errors, error handling failures, input validation, state management), consult **`references/bug-patterns.md`**.
For language-specific debugging strategies (JS/Python/Java/Rust/Go/C++), consult **`references/debug-strategies.md`**.
For automated error tracing, use **`scripts/trace-error.sh`**.

## Output Guidelines

- Always include `file:line` references for findings
- Categorize bugs by severity: Critical (crash/data loss), Major (wrong behavior), Minor (edge case)
- Provide confidence scores for root cause analysis
- Suggest minimal, targeted fixes that address the root cause
```

### ② 中文解读

**核心理念**：系统化 bug 定位方法论：复现→追踪→根因→修→验。根治"只修症状不修根因"。

**五步法**：
1. **Reproduce 复现**：精确错误信息或堆栈、识别复现条件（环境/输入/状态/时序）、确认可复现（一次性偶发需不同处理）
2. **Trace 追踪**（反向调用链）：从**错误显现点**（file:line）出发、**反向**沿调用链到源头、追踪产生问题状态的**数据流**、映射**所有**可能触发同一错误的代码路径
3. **Root Cause 根因**（非症状）：问"什么**不变量**被破坏？什么**假设**被违反？"；置信度 0-100（0 推测无证据 / 50 可能未验证 / 80 代码强证据 / 100 可演示精确复现）；找**所有**边界和隐藏触发——只修症状保证复发
4. **Fix 修根因**：修根本原因非症状、确保修复覆盖**所有**已识别触发、保持最小精准（不过度工程）
5. **Verify 验证**：跑现有测试确认无回归、验证修复处理所有边界、检查替代触发路径也已处理

**Bug 模式库**：30+ 模式（空指针/竞态并发/内存资源/逻辑错误/错误处理失败/输入校验/状态管理）在 references/bug-patterns.md；语言调试策略在 references/debug-strategies.md。

**输出要求**：始终含 file:line、按严重度分级（Critical 崩溃数据丢失 / Major 错行为 / Minor 边界）、给根因置信度、建议最小精准修复。

### ③ 使用示例

**触发**：用户说"支付接口偶发 500，帮我查下"或"这里为啥报空指针"

**执行流程**：复现 → 反向追踪调用链+数据流 → 找根因+置信度 → 修根因 → 验证+查回归

**示例输出**：
```
## Bug Hunting — 支付偶发 500

### Root Cause: [置信度 85/100]
- 错误点: payment/handler.go:120
- 调用链: Handler → Service → Gateway → (超时未处理)
- 不变量被破坏: 假设"网关总在 5s 内响应"
- 所有触发: 网络抖动超 5s / 网关高负载 / 重试风暴

### Fix (最小精准)
- 加 context 超时 + 重试上限 (3 次指数退避)
- 幂等键防重复扣款

### Verify
- 跑 payment 包测试: 全过
- 新增网关超时测试: 通过
```

**脚本**：`bash scripts/trace-error.sh "NullPointerException" src/` 自动追踪错误抛出点/处理点/近期 git 改动。

---

## 7. Security Patterns 安全审查

### ① SKILL.md 正文（英文原版，可直接加载）

```markdown
---
name: Security Patterns
description: This skill should be used when the user asks to "check for security issues", "audit security", "find vulnerabilities", "is this code secure", "injection risk", "XSS", "SQL injection", "command injection", "dangerous code", or mentions security review, vulnerability scanning, OWASP, or secure coding.
version: 0.1.0
---

# Security Patterns Skill

Pattern-based and vulnerability-class-based security review. Zero tolerance for silent failures and injection risks.

## Nine Pattern Checks (regex/substring on edits)

These run as fast pre-filters on code changes:

1. **Command injection**: `os.system`, `subprocess` with shell=True, `exec()` with user input
2. **XSS**: `innerHTML`, `dangerouslySetInnerHTML`, unescaped template literals in HTML
3. **eval usage**: `eval(`, `Function(`, `new Function` with dynamic content
4. **Dangerous HTML**: unescaped user input rendered to DOM
5. **Pickle deserialization**: `pickle.loads`, `yaml.load` (unsafe), untrusted data
6. **os.system calls**: shell execution with string concatenation
7. **SQL injection**: string-concatenated queries, `execute("..." + user_input)`
8. **Hardcoded secrets**: API keys, passwords, tokens in source
9. **Path traversal**: `../` in file paths, user-controlled path joins

## Vulnerability Classes (25+)

### Injection
- **SQL injection**: use parameterized queries, never string concat
- **Command injection**: use argument arrays, never shell=True with user input
- **LDAP/NoSQL injection**: validate and parameterize
- **Log injection**: sanitize newlines in log input
- **Template injection**: avoid eval in template engines

### Cross-Site
- **XSS**: escape output, use textContent not innerHTML, CSP headers
- **CSRF**: anti-CSRF tokens, SameSite cookies
- **SSRF**: validate/whitelist outbound URLs, block internal IPs
- **Open redirect**: validate redirect targets

### Auth & Access
- **Broken auth**: strong password hashing (bcrypt/argon2), session invalidation
- **Privilege escalation**: check authz on every privileged operation
- **Missing access control**: verify object ownership, IDOR prevention
- **JWT issues**: verify signature, check expiry, don't store secrets in payload

### Data
- **Sensitive data exposure**: encrypt at rest/in transit, no secrets in logs
- **Insecure deserialization**: don't pickle/yaml.load untrusted data
- **Path traversal**: canonicalize paths, reject `../`, use allowlists
- **XXE**: disable external entity processing in XML parsers

### Crypto
- **Weak crypto**: use AES-GCM/ChaCha20, never MD5/SHA1 for passwords
- **Hardcoded keys**: use key management (KMS), not source code
- **Weak randomness**: use `secrets`/`crypto.random`, not `random` for security

### Resource & DoS
- **ReDoS**: catastrophic backtracking regex, test with evil inputs
- **Zip bomb / billion laughs**: limit decompressed size/depth
- **Algorithmic complexity attacks**: pathological input → O(n²)
- **Resource exhaustion**: rate limiting, connection limits

### Config
- **Default credentials**: change defaults, fail closed
- **Verbose errors**: don't leak stack traces/secrets to users
- **Missing security headers**: HSTS, X-Content-Type-Options, CSP
- **Insecure dependencies**: pin and audit (npm audit, pip-audit)

## Dangerous Commands to Block

These should never run unguarded:
- `rm -rf /`, `rm -rf $HOME`, `rm -rf ~`, `rm -rf C:\Windows`
- `mkfs.*` (format filesystem)
- `dd if=* of=/dev/sd*` (raw disk write)
- `:(){ :|:& };:` (fork bomb)
- `chmod -R 777 /`
- `curl/wget | sh` (remote script execution)

## Review Process

For security review of code changes:
1. **Identify all input boundaries**: where does untrusted data enter?
2. **Trace data flow**: does user input reach a sink (query/exec/render/file)?
3. **Check sanitization**: is input validated/escaped before the sink?
4. **Verify authz**: does every privileged path check permissions?
5. **Scan for dangerous patterns** (the 9 checks above)
6. **Assess severity**: Critical (RCE/data breach) / High (privilege escalation) / Medium (info leak) / Low (hardening)

## Output Format

For each finding:
- **Severity**: Critical / High / Medium / Low
- **Location**: `file:line`
- **Vulnerability class**: (e.g., "SQL Injection")
- **Issue**: what's wrong, with concrete attack vector
- **Impact**: what an attacker could do
- **Fix**: specific secure code change

For the full pattern regex library and OWASP mapping, consult **`references/vulnerability-classes.md`**.
For automated pattern scanning, use **`scripts/scan-patterns.sh`**.
```

### ② 中文解读

**核心理念**：基于模式 + 漏洞类别的安全审查。对静默失败和注入风险零容忍。

**9 类快速模式预筛**（正则/子串扫代码改动）：
1. **命令注入**：`os.system`、`subprocess(shell=True)`、`exec()` 带用户输入
2. **XSS**：`innerHTML`、`dangerouslySetInnerHTML`、HTML 中未转义模板字符串
3. **eval 用法**：`eval(`、`Function(`、`new Function` 带动态内容
4. **危险 HTML**：未转义用户输入渲染到 DOM
5. **Pickle 反序列化**：`pickle.loads`、不安全 `yaml.load`、不可信数据
6. **os.system 调用**：字符串拼接的 shell 执行
7. **SQL 注入**：字符串拼接查询、`execute("..."+user_input)`
8. **硬编码密钥**：源码中 API key/密码/token
9. **路径穿越**：文件路径中 `../`、用户可控路径拼接

**25+ OWASP 漏洞类**：
- **注入**：SQL（用参数化查询，禁字符串拼接）/ 命令（用参数数组，禁 shell=True 带用户输入）/ LDAP-NoSQL / 日志注入（清理换行）/ 模板注入（禁 eval）
- **跨站**：XSS（转义输出、用 textContent 非 innerHTML、CSP 头）/ CSRF（token、SameSite cookie）/ SSRF（验证白名单出站 URL、屏蔽内网 IP）/ 开放重定向（验证重定向目标）
- **认证授权**：弱认证（bcrypt/argon2 强哈希、session 失效）/ 提权（每个特权操作查 authz）/ 缺失访问控制（验证对象所有权、防 IDOR）/ JWT 问题（验签、查过期、payload 不存密钥）
- **数据**：敏感数据泄露（静态传输加密、日志不存密钥）/ 不安全反序列化（禁 pickle/yaml.load 不可信数据）/ 路径穿越（规范化路径、拒 `../`、用白名单）/ XXE（禁 XML 解析器外部实体）
- **加密**：弱加密（AES-GCM/ChaCha20、密码禁 MD5/SHA1）/ 硬编码密钥（用 KMS 非源码）/ 弱随机（安全用 `secrets`/`crypto.random` 非 `random`）
- **资源与 DoS**：ReDoS（灾难回溯正则、用恶意输入测）/ Zip bomb-亿万笑声（限解压大小深度）/ 算法复杂度攻击（病态输入→O(n²)）/ 资源耗尽（限流、连接限制）
- **配置**：默认凭证（改默认、fail closed）/ 详细错误（不向用户泄露堆栈/密钥）/ 缺失安全头（HSTS、X-Content-Type-Options、CSP）/ 不安全依赖（pin + 审计 npm audit/pip-audit）

**危险命令黑名单**（绝不无防护运行）：`rm -rf /`、`rm -rf $HOME`、`mkfs.*`、`dd if=* of=/dev/sd*`、fork bomb `:(){ :|:& };:`、`chmod -R 777 /`、`curl/wget | sh`。

**审查流程**：识别所有输入边界 → 追踪数据流（用户输入是否到 sink：query/exec/render/file）→ 检查清理（sink 前是否验证转义）→ 验证 authz（每特权路径查权限）→ 扫危险模式（9 检查）→ 评估严重度（Critical RCE/数据泄露 / High 提权 / Medium 信息泄露 / Low 加固）。

**输出**：每发现含 严重度 / 位置 file:line / 漏洞类 / 问题（含具体攻击向量）/ 影响（攻击者能做什么）/ 修复（具体安全代码变更）。

### ③ 使用示例

**触发**：用户说"这段代码安全吗"或"上线前做个安全审计"

**示例输出**：
```
## Security Findings

### [Critical] SQL 注入
- 位置: order/query.go:88
- 漏洞类: SQL Injection
- 攻击向量: orderID 参数拼接进 query, 注入 `' OR 1=1 --` 可读全表
- 影响: 数据泄露
- 修复: 参数化查询 `db.Query(ctx, "...WHERE id=$1", orderID)`

### [High] 硬编码密钥
- 位置: config.go:15 `apiKey = "sk-xxx"`
- 修复: 改用环境变量/KMS

### [Medium] 详细错误泄露
- 位置: handler.go:200 返回 stack trace 给用户
- 修复: 生产环境返回通用错误, 详细日志记服务端
```

**脚本**：`bash scripts/scan-patterns.sh` 自动扫 9 类危险模式。

---

# 二、6 个生命周期扩展技能

---

## 8. Requirement Analysis 需求分析

### ① SKILL.md 正文（英文原版，可直接加载）

```markdown
---
name: Requirement Analysis
description: This skill should be used when the user asks to "analyze this requirement", "break down the requirement", "clarify requirements", "what does the customer actually need", "write user stories", "acceptance criteria upfront", "INVEST", "requirement decomposition", "scope a feature", "definition of done", or mentions requirements gathering, business analysis, requirement clarification, or feature scoping before development.
version: 0.1.0
---

# Requirement Analysis Skill

Analyze and decompose a requirement **before** any design or code. Goal: eliminate "built the wrong thing" by surfacing ambiguity, defining acceptance criteria upfront, and estimating impact scope. This is the front-end of the whole SDLC — its outputs feed directly into Acceptance Testing and Design.

## Core Principle: Clarify Before Build

The cost of a misunderstood requirement compounds: 1× to fix at requirement, 10× at design, 100× after release. So this skill's job is to **find everything ambiguous now** and convert it into concrete, testable acceptance criteria.

## Methodology

### Step 1: Restate the Requirement in Your Own Words
- Paraphrase the requirement back to confirm understanding
- Identify the **who** (role), **what** (capability), **why** (business value)
- If you can't restate it cleanly, the requirement is ambiguous — flag it

### Step 2: Decompose with INVEST
Split the requirement into stories that are:
- **I**ndependent, **N**egotiable, **V**aluable, **E**stimable, **S**mall, **T**estable
- A story failing INVEST is a smell — too big, too vague, or untestable
- Output: a story list, each with a one-line capability

### Step 3: Surface Ambiguity (Clarification Backlog)
Actively hunt for what's **not stated**:
- Edge cases the requirement is silent on (what if X fails? empty? concurrent?)
- Implicit assumptions (about input shape, ordering, external behavior)
- Out-of-scope boundaries (what explicitly is NOT being built?)
- Non-functional needs (performance, scale, availability, security)
- Each ambiguity → a **clarification question** for the stakeholder
- Default: **never guess on a requirement** — list it as a question

### Step 4: Acceptance Criteria Upfront (Given/When/Then)
Define acceptance **before** design, not after coding:
- Each story → 1+ acceptance criteria in Given/When/Then
- Cover happy path + business-relevant failure paths
- Each criterion must be **concrete and testable** (no "works correctly")
- These criteria are the **contract** handed to Acceptance Testing — they must map 1:1

### Step 5: Impact Scope Assessment
- What existing features/modules does this touch?
- Which dependencies are involved (services, data, config)?
- Who are the downstream consumers that may break?
- Output feeds the Change Impact Analysis skill

### Step 6: Definition of Done (DoD)
- Explicit checklist of what "done" means (not just "code written")
- Include: acceptance criteria met, tests pass, docs updated, no open clarifications

## Pitfalls
- ❌ Accepting vague requirements ("make it fast", "works correctly") — force concrete definitions
- ❌ Designing solutions here — this skill is about **what** and **why**, not **how** (that's Design)
- ❌ Skipping clarification — guessing silently creates the most expensive bugs
- ❌ Writing acceptance criteria after coding — they bias toward what was built, not what's needed

## Output Format
\```
## Requirement Analysis
### Restatement: [one-paragraph understanding]
### Stories (INVEST-checked): [list]
### Clarification Backlog: [N open questions for stakeholder]
### Acceptance Criteria (Given/When/Then): [per story]
### Impact Scope: [touched modules, deps, downstream consumers]
### Definition of Done: [checklist]
### Gate: [READY FOR DESIGN | BLOCKED — open clarifications]
\```

## Gate
Proceed to Design **only when**: all critical clarifications resolved, acceptance criteria written, DoD defined. Unresolved clarifications block downstream work.

## Resources

For INVEST walkthrough, ambiguity-hunting question banks, and DoD templates, consult **`references/requirement-templates.md`**.
For automated extraction of acceptance-criteria-shaped sentences from requirement text, use **`scripts/extract-acceptance-criteria.sh`**.
```

### ② 中文解读

**核心理念**：在设计与编码**之前**拆解需求——消除"做错了需求"。逼出歧义、前置验收标准、评估影响范围。是整个 SDLC 最前端，输出喂给 Acceptance Testing 和 Design。

**核心原则：先澄清再做**。误解需求的成本复利式增长：需求阶段修 1×、设计阶段 10×、发布后 100×。所以任务是**现在就找出所有歧义**，转成具体可测的验收标准。

**6 步方法论**：
1. **用自己的话复述需求**：确认理解；识别 who（角色）/ what（能力）/ why（业务价值）；复述不清 = 需求模糊 → 标记
2. **用 INVEST 拆解**：故事要 独立(I)/可协商(N)/有价值(V)/可估(E)/小(S)/可测(T)；不满足 INVEST 是坏味道（太大/太模糊/不可测）
3. **猎杀歧义（澄清待办）**：主动找**没说**的——需求沉默的边界（X 失败？空？并发？）、隐含假设、范围外（明确不做什么）、非功能需求（性能/规模/可用性/安全）；每条歧义→给干系人的**澄清问题**；默认**需求上绝不猜**——记成问题
4. **验收标准前置**（Given/When/Then）：设计前定义，非编码后；每故事≥1 条；覆盖成功路径+业务相关失败路径；必须**具体可测**（不要"正常工作"）；这些标准是交给 Acceptance Testing 的**契约**，必须 1:1 映射
5. **影响范围评估**：动哪些现有功能/模块？涉及哪些依赖（服务/数据/配置）？哪些下游消费方可能坏？输出喂给 Change Impact Analysis
6. **完成定义 DoD**：明确"完成"清单（非仅"代码写完"）——含验收标准达标、测试通过、文档更新、无待澄清问题

**坑**：接受模糊需求（"做快点""正常工作"→强制具体定义）/ 这里设计方案（这里管 what/why，不管 how）/ 跳过澄清（静默猜测制造最贵的 bug）/ 编码后写验收标准（偏向已构建的而非需要的）。

**门禁**：所有关键澄清解决、验收标准写好、DoD 定义后才能进 Design。未解决澄清阻塞下游。

### ③ 使用示例

**触发**：用户说"帮我拆解这个退款需求"或"理清这个功能的验收标准"

**示例输出**：
```
## Requirement Analysis — 退款功能

### Restatement: 客户可在下单后申请退款，系统按规则计算金额并通知支付网关。

### Stories (INVEST-checked)
- S1: 客户申请全额退款
- S2: 客户申请部分退款
- S3: 系统拒绝超期退款

### Clarification Backlog (3 个待问业务方)
1. 退款窗口是 30 天还是 14 天? 新老用户是否一致?
2. 部分退款是否允许多次? 上限?
3. 退款失败(网关拒绝)后订单状态如何?

### Acceptance Criteria
S1: Given 订单 20 天前全额支付 / When 客户申请全额退款 / Then 退全额 + 状态变 refunded + 发邮件

### Impact Scope
- 触动: order-service, payment-gateway, notification
- 下游消费方: 财务报表、库存回滚

### DoD: 验收过 + 测试过 + 文档更新 + 无待澄清问题

### Gate: BLOCKED — 3 个待澄清问题阻塞, 需先问业务方
```

**脚本**：`bash scripts/extract-acceptance-criteria.sh requirements/` 扫需求文本提取 Given/When/Then 句和歧义词。

---

## 9. Design & API Design 设计/接口设计

### ① SKILL.md 正文（英文原版，可直接加载）

```markdown
---
name: Design & API Design
description: This skill should be used when the user asks to "design the solution", "API design", "interface design", "data model", "technical approach", "design review", "architecture decision", "ADR", "contract-first design", "OpenAPI", "schema design", "review this design", or mentions solution design, API contract definition, or technical trade-off evaluation before implementation.
version: 0.1.0
---

# Design & API Design Skill

Design the solution **before** code: contract-first API design, data model, and a recorded architecture decision (ADR). Goal: decide the "how" once, review it adversarially, and avoid rewriting during implementation. Sits between Requirement Analysis (the "what") and Implementation (the "build").

## Core Principle: Contract-First, Decision-Recorded

The most expensive design mistakes are the unexamined ones. So: define the **interface contract first** (consumers can build against it immediately), write down **why** each decision was made (ADR), and **review the design adversarially** before a line of code exists.

## Methodology

### Step 1: Restate the Problem (from Requirement Analysis)
- Carry forward the acceptance criteria and impact scope from Requirement Analysis
- Confirm: this design must satisfy these criteria and stay within this scope

### Step 2: Contract-First API Design
Define the interface before implementation:
- **Endpoints / operations**: name, method, path, purpose
- **Request schema**: fields, types, required/optional, constraints, examples
- **Response schema**: success + error shapes, status codes
- **Errors**: explicit error catalog (code, message, when)
- **Idempotency**: is the operation idempotent? how are retries handled?
- **Pagination / filtering / sorting**: if list operations exist
- **Versioning**: how will breaking changes be versioned?
- Emit as OpenAPI/JSON Schema so it's machine-checkable and consumers can mock against it

### Step 3: Data Model Design
- Entities, relationships, cardinality
- Primary/foreign keys, indexes (query-driven indexing)
- Constraints and invariants (uniqueness, not-null, referential integrity)
- Migrations: is the change backward-compatible? can it be rolled back?
- Data lifecycle: retention, archival, PII handling

### Step 4: Architecture Decision Record (ADR)
For each non-trivial decision, record:
- **Context**: what's the problem and constraints?
- **Options considered**: 2+ alternatives with trade-offs
- **Decision**: which option, and why
- **Consequences**: what this enables and what it costs
- Lightweight ADRs beat unwritten decisions — they prevent "why did we do this?" later

### Step 5: Adversarial Design Review
Reuse Code Review Checklist's verification patterns on the **design** (not code):
- **Correctness lens**: can the design satisfy every acceptance criterion?
- **Failure lens**: what happens when each dependency fails? partial failure?
- **Scale lens**: does it hold at 10× / 100× current load?
- **Change lens**: how hard to evolve without breaking consumers?
- **Security lens**: where does untrusted data enter? authz boundaries?
- Kill the design (iterate) if it can't satisfy a criterion — cheaper now than after build

## Design Smells (reject the design if present)
- ❌ No error contract defined (errors are where integrations break)
- ❌ Breaking change with no migration path
- ❌ Tight coupling: one change forces changes in unrelated consumers
- ❌ Hidden state / side effects not declared in the contract
- ❌ Premature optimization without a measured need
- ❌ No ADR for a decision that has real alternatives

## Output Format
\```
## Design & API Design
### Problem: [restated from Requirement Analysis]
### API Contract: [endpoints + schemas + error catalog + idempotency + versioning]
### Data Model: [entities, indexes, constraints, migration plan]
### ADRs: [list of decisions with rationale]
### Adversarial Review: [N lenses checked, M risks]
### Gate: [DESIGN APPROVED | REJECTED — reasons]
\```

## Gate
Proceed to Implementation **only when**: contract satisfies all acceptance criteria, error catalog complete, migration/rollback path defined, adversarial review passed. A rejected design loops back to Step 2.

## Notes
- This skill defines contracts — implementation specifics belong in the Implementation Guide skill
- For breaking changes, the migration plan is mandatory, not optional
- The API contract doubles as the seed for Integration Testing's consumer-driven contracts

## Resources

For API design checklists, error-catalog templates, ADR format, and schema-design anti-patterns, consult **`references/design-checklist.md`**.
For automated contract linting, use **`scripts/scan-api-contract.sh`**.
```

### ② 中文解读

**核心理念**：编码前设计解决方案——契约优先 API 设计、数据模型、ADR 架构决策记录。一次定好"怎么做"、对抗式审查、避免实现期返工。位于 Requirement Analysis（做什么）和 Implementation（构建）之间。

**核心原则：契约优先，决策留痕**。最贵的设计错误是没审视的。所以：先定**接口契约**（消费方可立即对着开发）、写下**为什么**这么决策（ADR）、写代码前**对抗式审设计**。

**5 步方法论**：
1. **复述问题**（承接 Requirement 的验收标准和影响范围）：确认设计满足这些标准且在范围内
2. **契约优先 API 设计**：实现前定接口——端点（名/方法/路径/目的）/ 请求 schema（字段/类型/必选/约束/示例）/ 响应 schema（成功+错误形状/状态码）/ 错误目录（码/消息/何时）/ 幂等（是否幂等？重试如何处理？）/ 分页过滤排序（如有列表）/ 版本（破坏性变更如何版本化）；输出为 OpenAPI/JSON Schema 机器可查、消费方可 mock
3. **数据模型设计**：实体/关系/基数；主外键/索引（查询驱动建索引）；约束不变量（唯一/非空/引用完整性）；迁移（向后兼容？可回滚？）；数据生命周期（保留/归档/PII）
4. **ADR 架构决策记录**：每非平凡决策记 背景（问题+约束）/ 考虑的选项（2+ 备选+权衡）/ 决定（选哪个+为什么）/ 后果（启用什么+代价什么）；轻量 ADR 胜过没记录——防"当初为啥这么做"
5. **对抗式设计评审**（复用 Code Review Checklist 验证模式审**设计**非代码）：正确性镜头（设计能否满足每条验收标准？）/ 失败镜头（每依赖失败会怎样？部分失败？）/ 规模镜头（10×/100× 负载撑得住？）/ 变更镜头（演进不破坏消费方有多难？）/ 安全镜头（不可信数据从哪进？authz 边界？）；不能满足标准就毙掉迭代——现在比构建后便宜

**设计坏味道**（出现即驳回）：无错误契约定义（集成在错误处崩）/ 破坏性变更无迁移路径 / 紧耦合（一处改动迫使无关消费方改）/ 隐藏状态副作用未在契约声明 / 无测量依据的过早优化 / 有真备选的决策无 ADR。

**门禁**：契约满足所有验收标准、错误目录完整、迁移/回滚路径定义、对抗评审通过才进实现。驳回则回 Step 2。

**注意**：本技能定义契约——实现细节属 Implementation Guide；破坏性变更迁移方案强制非可选；API 契约兼作 Integration Testing 消费方驱动契约的种子。

### ③ 使用示例

**触发**：用户说"设计一下退款接口的契约"或"做个技术方案评审"

**示例输出**：
```
## Design & API Design — 退款 API

### API Contract
POST /v1/orders/{id}/refund
Request: { amount, reason }
Response 200: { refundId, status, refundedAmount }
Errors:
| code | http | when | retryable |
| REFUND_EXPIRED | 409 | 超30天 | No |
| REFUND_AMOUNT_EXCEED | 422 | 金额超订单 | No |
| GATEWAY_FAILED | 422 | 网关失败 | Yes |
幂等: Idempotency-Key 头防重复
版本: /v1, 破坏性变更升 /v2

### Data Model
- orders 表加 refunded_amount 列 (向后兼容, 可回滚)
- 迁移: expand-then-contract (先加列, 再读, 后删旧)

### ADR-001: 退款用同步而非异步
- 选项A 同步(选): 简单, 用户即时反馈
- 选项B 异步: 解耦但需轮询
- 决定: 同步, 因退款量小(<100QPS)

### Adversarial Review: 6 镜头过, 0 风险

### Gate: DESIGN APPROVED
```

**脚本**：`bash scripts/scan-api-contract.sh api/openapi.yaml` 扫契约缺口。

---

## 10. Implementation Guide 开发实现

### ① SKILL.md 正文（英文原版，可直接加载）

```markdown
---
name: Implementation Guide
description: This skill should be used when the user asks to "implement this feature", "write the code", "TDD", "red green refactor", "code this up", "follow the design", "implement the API contract", "scaffold the module", "small steps", "make it pass", or mentions implementation, coding, TDD loop, or building from a design/contract.
version: 0.1.0
---

# Implementation Guide Skill

Bridge between Design and Review: implement code in small, verified steps using the TDD red-green-refactor loop, carrying forward the design contract and acceptance criteria. Goal: when code reaches review, it already has tests and follows the contract — no "implement then bolt on tests later." Sits between Design & API Design (the "how") and Code Review Checklist.

## Core Principle: Small Steps, Verified Each Step

The biggest implementation risk is writing a large chunk then discovering it diverges from the design or breaks something. So: **write a failing test, make it pass, refactor — repeat**. Each step is small enough to verify in seconds, and the design contract is the constant reference.

## Methodology

### Step 0: Carry Forward (from Design & Requirement Analysis)
Before writing any code, confirm you have:
- The **API contract** from Design & API Design (endpoints, schemas, error catalog)
- The **acceptance criteria** from Requirement Analysis (Given/When/Then)
- The **impact scope** (what existing code this touches)
- If any is missing → stop, go back to those skills (don't implement against a guessed design)

### Step 1: TDD Red-Green-Refactor Loop
For each unit of behavior:
1. **Red**: write a failing test that encodes ONE acceptance criterion / behavior
   - Test describes the **desired behavior**, not the implementation
   - If you can't write the test, the design is unclear — go back
2. **Green**: write the minimum code to make the test pass
   - Minimal, ugly is fine — don't optimize yet
   - Don't add behavior not required by the test (YAGNI)
3. **Refactor**: improve structure without changing behavior
   - Tests must stay green throughout
   - Remove duplication, clarify names, extract — but no new behavior

### Step 2: Contract-Driven Implementation
- Implement exactly to the **API contract** from Design — no extra fields, no missing fields
- Every error case in the error catalog → an implementation path + a test
- If implementation reveals the contract was wrong → go back to Design, update the ADR; don't silently diverge

### Step 3: Small Commits
- Commit at green points (one behavior = one commit)
- Use **Conventional Commits**: `feat:`, `fix:`, `refactor:`, `test:`, `docs:`, `chore:`
- Each commit should be revertable in isolation
- Avoid "and also" commits (one logical change per commit)

### Step 4: Isolate Concurrent Work
- If multiple changes coexist, use a **worktree** to isolate this implementation
- Don't mix unrelated changes in the same branch

### Step 5: Align to Project Conventions
- Match existing code style (check CLAUDE.md / linting config / existing patterns)
- Naming, file organization, error handling style — follow what's there, don't invent
- If the project has a convention, use it; if not, ask before inventing one

### Step 6: Pre-Review Self-Check
Before handing to Code Review:
- All acceptance criteria have passing tests
- No `TODO`/`FIXME` left without a tracked follow-up
- No commented-out code, no debug logging left in
- Linting / type-check passes
- You've run the Change Impact Analysis must-run test set

## Pitfalls
- ❌ Writing implementation first, tests "later" — "later" never comes; bugs slip through
- ❌ Big-bang implementation — unverifiable, hard to review, hard to revert
- ❌ Implementing beyond the contract ("while I'm here, let me also…") — scope creep, YAGNI violation
- ❌ Tests coupled to implementation (testing private internals) — brittle, breaks on refactor
- ❌ Silent divergence from the design contract — update the design, don't drift

## Output Format
\```
## Implementation Guide
### Carried Forward: [contract + acceptance criteria + impact scope confirmed]
### TDD Loop: [N red-green-refactor cycles, each behavior tested]
### Commits: [conventional-commit list, each revertable]
### Self-Check: [criteria met, lint pass, must-run tests green]
### Gate: [READY FOR REVIEW | BLOCKED — missing contract/coverage]
\```

## Gate
Proceed to Code Review **only when**: every acceptance criterion has a passing test, contract implemented exactly, lint/type-check clean, must-run test set green.

## Notes
- This skill implements **to** the design — it doesn't design. If the design is wrong, go back to Design & API Design
- TDD is not optional here; the value is the test-first ordering, not the test count
- For pure refactor work, the loop is: keep tests green → refactor → verify still green

## Resources

For TDD patterns by code-type, conventional-commit reference, and self-check checklists, consult **`references/implementation-patterns.md`**.
For running the project's test suite before review, use **`scripts/pre-review-check.sh`** (shared with Test Strategy).
```

### ② 中文解读

**核心理念**：桥接设计与审查——用 TDD 红绿重构循环、按契约实现、小步提交，让代码到 review 时已有测试且符合契约。根治"先实现后补测试"。位于 Design（怎么做）和 Code Review 之间。

**核心原则：小步、每步验证**。最大实现风险是写一大块后发现偏离设计或破坏东西。所以：**写失败测试→让它过→重构，循环**。每步小到几秒可验，设计契约是恒定参照。

**6 步方法论**：
0. **承接**（来自 Design & Requirement Analysis）：编码前确认有 API 契约（端点/schema/错误目录）、验收标准（Given/When/Then）、影响范围（动哪些现有代码）；缺任一→停下回那些技能（别对着猜的设计实现）
1. **TDD 红绿重构循环**（每行为单元）：红=写一个失败测试编码一条验收标准/行为（测描述**期望行为**非实现；写不出测试=设计不清→回去）/ 绿=写最小代码让它过（最小丑也无妨，先别优化；不加测试没要求的行为 YAGNI）/ 重构=不改行为优化结构（测试全程保持绿；去重、清晰命名、提取——但无新行为）
2. **契约驱动实现**：严格按 Design 的**API 契约**实现——不多字段不缺字段；错误目录每条→实现路径+测试；实现中发现契约错→回 Design 更新 ADR，别静默偏离
3. **小步提交**：绿点提交（一行为=一提交）；用**Conventional Commits**（feat/fix/refactor/test/docs/chore）；每提交可单独 revert；避免"顺便"提交（一逻辑变更一提交）
4. **隔离并发工作**：多变更共存用**worktree** 隔离；别在同一分支混无关变更
5. **对齐项目规范**：匹配既有代码风格（查 CLAUDE.md/lint 配置/既有模式）；命名/文件组织/错误处理风格——跟随既有，别发明；项目有规范就用，没有就先问再发明
6. **评审前自检**：所有验收标准有过测、无未跟踪的 TODO/FIXME、无注释代码/调试日志、lint/type-check 过、跑了 Change Impact 的 must-run 测试集

**坑**：先实现后补测试（"以后"从不到来，bug 漏过）/ 大块实现（不可验、难审、难 revert）/ 越界实现（"顺便也…",YAGNI 违反）/ 测试耦合实现（测私有内部，脆弱重构即坏）/ 静默偏离设计契约（更新设计，别漂移）。

**门禁**：每条验收标准有过测、契约精确实现、lint/type 干净、must-run 测试集绿才进 Code Review。

**注意**：本技能实现**到**设计——不设计；设计错回 Design & API Design；TDD 非可选——价值在测试先行的顺序非测试数量；纯重构循环是 保持测试绿→重构→验仍绿。

### ③ 使用示例

**触发**：用户说"按设计实现退款功能"或"TDD 写这个"

**示例输出**：
```
## Implementation Guide — 退款功能

### Carried Forward: 契约(POST /refund) + 3 验收标准 + 影响(order/payment/notification) 已确认

### TDD Loop (3 循环)
1. Red: 写"全额退款"失败测试 → Green: 最小实现 → Refactor: 提取金额计算
2. Red: 写"超期拒绝"测试 → Green: 加时间判断 → Refactor: 提取 RefundPolicy
3. Red: 写"部分退款"测试 → Green: 实现 → Refactor: 去重

### Commits
- feat(refund): add full refund endpoint
- feat(refund): reject expired refund
- refactor(refund): extract RefundPolicy

### Self-Check: 验收3过 + lint 过 + must-run 全绿

### Gate: READY FOR REVIEW
```

**脚本**：`bash scripts/pre-review-check.sh` 跑测试 + lint + type-check 门禁。

---

## 11. Regression Acceptance 回归验收

### ① SKILL.md 正文（英文原版，可直接加载）

```markdown
---
name: Regression Acceptance
description: This skill should be used when the user asks to "verify the fix", "regression test", "did this break anything", "confirm no regression", "re-accept after change", "smoke test after change", "make sure nothing else broke", "post-fix verification", or needs to validate that a bug fix or feature change didn't break existing behavior, and that acceptance criteria still hold.
version: 0.1.0
---

# Regression Acceptance Skill

The closed-loop verification **after** a change (bug fix or feature modification): confirm the change works AND nothing else broke AND acceptance criteria still hold. Distinct from first-time Acceptance Testing (which validates new behavior) — this validates that **existing behavior survived the change**. Eliminates "the fix worked but broke three other things."

## Core Principle: Change Must Not Regress What Already Worked

A fix that introduces a regression is not a fix — it's a relocated bug. So this skill verifies on **three axes simultaneously**: the change itself (did the fix work?), the blast radius (did anything else break?), and the acceptance criteria (do the original requirements still hold?).

## Methodology

### Step 1: Define What "Done" Means Here (carry-forward)
Pull from the prior stages:
- The **fix/change** itself (from Bug Resolution or Implementation Guide)
- The **acceptance criteria** (from Requirement Analysis — must still pass)
- The **change impact / blast radius** (from Change Impact Analysis — defines what to re-test)
- If impact analysis wasn't done → run Change Impact Analysis first (don't guess the regression set)

### Step 2: Verify the Change Itself (the fix worked)
- The reproduction case for the bug now passes
- The new behavior matches the design contract
- Edge cases from Bug Hunting's root-cause analysis are all addressed

### Step 3: Run the Must-Run Regression Set (blast radius)
From Change Impact Analysis:
- **Must-run tests**: every test exercising the changed code → run, all green
- **Must-update tests**: tests that asserted the OLD (now-changed) behavior
  - For each failure here: **decide** — did this test assert obsolete behavior (update it) or catch a real regression (the change is wrong)?
  - This distinction is the crux — never blindly delete a failing test

### Step 4: Smoke Test Critical Paths
Even when unit/integration tests pass, run a **manual smoke** of the highest-risk user-facing paths:
- The path that had the bug (regression of the regression)
- Critical business flows (login, checkout, payment — whatever the project's crown jewels are)
- The integration points the change touches (see Integration Testing)

### Step 5: Re-Verify Acceptance Criteria
- Re-run the acceptance tests from Requirement Analysis / Acceptance Testing
- The change must not have broken any **previously passing** acceptance scenario
- If a scenario now fails → either the change is wrong, or the acceptance criteria need updating (route back to Requirement Analysis)

### Step 6: Regression Decision
- All three axes green → change ACCEPTED, ready to merge/release
- Any axis fails → change REJECTED, loop back (to Bug Resolution fix stage, or Implementation)

## Distinguishing Real Regression from Obsolete-Assertion (the key skill)
When a test fails after a deliberate behavior change:
- **Obsolete assertion** (update the test): the test encoded the OLD behavior that was intentionally changed. Confirm via: does the test's assertion match the OLD expected output documented in the change's ADR/design? If yes → update test to new behavior.
- **Real regression** (the change is wrong): the test asserts a behavior that should NOT have changed. The change accidentally broke unrelated behavior. → reject the change.
- **Uncertain**: never assume "test is wrong." When unclear, treat as real regression and investigate — default to safety.

## Output Format
\```
## Regression Acceptance
### Change Verified: [fix works, edge cases addressed]
### Regression Set: [must-run: X/Y green; must-update: Z tests reviewed]
### Smoke Tests: [critical paths: pass/fail]
### Acceptance Re-Check: [all prior scenarios still pass | N broken]
### Decision: [ACCEPTED — ready to merge | REJECTED — loop back, reason]
\```

## Gate
Merge/release allowed **only when**: change verified + must-run set green + smoke pass + no previously-passing acceptance scenario broken.

## Integration Points
- **Bug Resolution Stage 4**: this skill IS the verification stage's regression half
- **Pre-Merge Quality**: regression acceptance is the evidence the quality gate needs
- **Change Impact Analysis**: provides the must-run/must-update sets this skill consumes

## Pitfalls
- ❌ Treating any failing test after a change as "the test is wrong" — that's how real regressions ship
- ❌ Skipping smoke tests because "unit tests pass" — integration and user-path bugs hide between layers
- ❌ Not re-running acceptance criteria — the original requirements silently stop holding
- ❌ No impact analysis → regression set is guessed → coverage gaps

## Resources

For the regression-vs-obsolete decision tree, smoke-test selection matrix, and regression suite design, consult **`references/regression-strategies.md`**.
For running the regression set, use **`scripts/run-regression.sh`**.
```

### ② 中文解读

**核心理念**：改动**之后**的闭环验证——确认改动有效、没破坏别的、验收标准仍成立。区别于首次 Acceptance Testing（验证新行为）——这个验证**既有行为在改动后存活**。根治"修好了但崩了三处"。

**核心原则：改动不得退化已工作的行为**。引入回归的修复不是修复——是搬家了的 bug。所以三轴同时验证：改动本身（修复有效？）/ 爆炸半径（别的坏没？）/ 验收标准（原需求还成立？）。

**7 步方法论**：
1. **定义此处"完成"含义**（承接）：改动本身（来自 Bug Resolution 或 Implementation Guide）/ 验收标准（来自 Requirement Analysis，必须仍过）/ 变更影响/爆炸半径（来自 Change Impact Analysis，定义重测什么）；没做影响分析→先做（别猜回归集）
2. **验证改动本身**（修复有效）：bug 复现 case 现在过 / 新行为匹配设计契约 / Bug Hunting 根因分析的边界都处理了
3. **跑 must-run 回归集**（爆炸半径）：来自 Change Impact Analysis——must-run 测试（每测试 changed code → 跑，全绿）/ must-update 测试（断言旧-现改-行为的测试，每失败处**决定**：断言过时行为[更新它] 还是抓到真回归[改动错]？此区分是关键，绝不盲删失败测试）
4. **冒烟关键路径**：单元/集成过了仍要**手动冒烟**最高风险用户路径——出 bug 的路径（回归的回归）/ 关键业务流（登录/结账/支付-项目的皇冠 jewels）/ 改动触及的集成点
5. **复检验收标准**：重跑 Requirement Analysis / Acceptance Testing 的验收测试；改动不得破坏任何**之前过**的验收场景；某场景现在失败→要么改动错，要么验收标准需更新（回 Requirement Analysis）
6. **回归决策**：三轴全绿→ACCEPTED 可合并/发布；任一失败→REJECTED 回退（回 Bug Resolution 修复阶段或 Implementation）

**核心区分技能（真回归 vs 旧断言）**：故意行为改动后测试失败时——
- **过时断言**（更新测试）：测试编码了被有意改掉的旧行为。确认：测试断言是否匹配改动的 ADR/设计里记录的旧期望输出？是→更新测试到新行为
- **真回归**（改动错）：测试断言不应变的行为。改动意外破坏无关行为→拒绝改动
- **不确定**：绝不假设"测试错"。不清时当真回归调查——默认安全

**门禁**：改动验证 + must-run 全绿 + 冒烟过 + 无之前过的验收场景被破坏，才允许合并/发布。

**衔接**：Bug Resolution Stage 4 即此技能的回归半边；Pre-Merge Quality 需此证据；消费 Change Impact 的 must-run/must-update 集。

**坑**：把改动后失败测试当"测试错"——真回归就这么上线 / 因"单元测试过"跳冒烟——集成和用户路径 bug 藏在层间 / 不复检验收标准——原需求静默失效 / 无影响分析→回归集是猜的→覆盖缺口。

### ③ 使用示例

**触发**：用户说"修完这个 bug 帮我确认没破坏别的"或"改完做个回归验证"

**示例输出**：
```
## Regression Acceptance — 退款 bug 修复

### Change Verified: 复现 case 过, 契约匹配, 边界(并发/超期)已处理

### Regression Set
- must-run: 12/12 绿 (退款相关测试)
- must-update: 2 个测试失败 → 审查:
  - test_refund_returns_full: 断言旧行为(30天)→现在改14天→OBSOLETE→更新
  - test_no_double_refund: 断言不应变行为→真回归→拒绝改动!

### Smoke Tests: 登录/下单/支付 关键路径全过

### Acceptance Re-Check: 之前 3 场景仍全过

### Decision: REJECTED — test_no_double_refund 抓到真回归, 幂等键缺失, 回 Bug Resolution 修复
```

**脚本**：`bash scripts/run-regression.sh` 或 `--smoke` 跑分层回归。

---

## 12. Release Ops 发布运维

### ① SKILL.md 正文（英文原版，可直接加载）

```markdown
---
name: Release Ops
description: This skill should be used when the user asks to "deploy this", "release to production", "rollout", "canary release", "rollback plan", "post-deploy verification", "go-live", "ship to prod", "release checklist", "monitor after deploy", "what if it goes wrong", or mentions production rollout, staged/canary deployment, rollback strategy, post-release health checks, or operational release procedures.
version: 0.1.0
---

# Release Ops Skill

The operational half of shipping: from "code passed Feature Release" to "live in production and verified healthy." Feature Release answers "can we ship?" — this skill answers "how do we ship safely, and how do we know it's healthy after?" Eliminates "deployed and hoped."

## Core Principle: Ship Safely, Verify Alive, Plan to Undo

Every release must have: a **staged rollout** (not big-bang), **post-deploy health verification** (golden signals), and a **rollback plan decided before deploy** (you can't think clearly during an incident). If you can't roll it back, you can't safely ship it.

## Methodology

### Step 1: Pre-Deploy Readiness (carry-forward)
Confirm from prior stages:
- Feature Release gave **SHIP** decision (all 6 quality gates passed)
- Regression Acceptance gave **ACCEPTED** (no regressions)
- Change Impact Analysis risk score + consumers-to-notify list
- If any missing → don't deploy, go back

### Step 2: Rollback Plan (decide BEFORE deploy)
- How do we undo this? (revert commit / redeploy previous version / feature flag off)
- Is the change reversible? (data migrations may not be — see expand-then-contract)
- What's the rollback trigger? (define the metric threshold, not "if it feels bad")
- Who has authority to roll back? (don't require a meeting during an incident)
- **If no clean rollback path exists → don't ship, or use a feature flag**

### Step 3: Staged Rollout Strategy
Choose and execute a rollout:
- **Feature flag** (off→on): safest — decouple deploy from release; can toggle off instantly
- **Canary**: deploy to a small % of traffic, watch, then increase (1% → 10% → 50% → 100%)
- **Staged (ring)**: internal → beta → production
- **Blue/green**: deploy to idle env, switch traffic, keep old as instant rollback
- **Big-bang**: avoid unless change is trivial and fully reversible
- Define **hold gates** between stages: what metrics must look healthy before increasing rollout?

### Step 4: Monitoring & Alerts (before traffic)
- **Golden signals** instrumented for the change: latency, traffic, errors, saturation
- Alerts set with the rollback-trigger thresholds (from Step 2)
- Dashboards open / on-call notified
- Logging at the right level (not too verbose, not silent on errors)
- If monitoring isn't ready → **deploy blocked** (you can't verify health without it)

### Step 5: Deploy
- Execute the rollout per Step 3's strategy
- Between stages: check the hold-gate metrics
- If any gate fails → pause, investigate, or roll back

### Step 6: Post-Deploy Health Verification
Watch golden signals after traffic hits:
- **Latency**: no degradation beyond baseline
- **Errors**: error rate within normal band (no new error spikes)
- **Traffic**: expected volume reaching the new code
- **Saturation**: resource usage (CPU/mem/connections) healthy
- **Business metrics**: the feature's KPI behaving as expected (conversions, success rate)
- Smoke the critical user paths (reuse Regression Acceptance's smoke set)
- Verify against the acceptance criteria in production (where feasible)

### Step 7: Rollback Decision (if unhealthy)
Trigger rollback when:
- Error rate exceeds the defined threshold
- Latency degrades beyond tolerance
- Business KPIs move the wrong way
- Any P0 incident symptom
- Execute the pre-decided rollback plan → verify rollback worked → begin post-mortem

### Step 8: Communicate & Document
- Notify consumers (from Change Impact Analysis) that the release went out
- Publish changelog (auto-generate from conventional commits)
- Schedule post-mortem if rolled back or if incidents occurred

## Output Format
\```
## Release Ops
### Readiness: [Feature Release SHIP + Regression ACCEPTED + Impact score]
### Rollback Plan: [method + trigger threshold + owner]
### Rollout Strategy: [flag/canary/staged/blue-green + stage gates]
### Monitoring: [golden signals instrumented + alerts set]
### Deploy: [stage-by-stage, gates checked]
### Post-Deploy Health: [latency/traffic/errors/saturation + KPIs]
### Outcome: [RELEASED ✅ | ROLLED BACK — reason + post-mortem scheduled]
\```

## Gate
"Released" only when: rollout reached 100% (or target) AND golden signals stable AND business KPIs on track. Any red signal during rollout → pause/rollback.

## Integration Points
- **Feature Release**: provides the SHIP decision this skill consumes
- **Regression Acceptance**: provides the smoke set reused post-deploy
- **Change Impact Analysis**: provides consumers-to-notify + risk score for rollout sizing

## Pitfalls
- ❌ Big-bang deploy without a rollback plan — "deployed and prayed"
- ❌ Deciding rollback criteria during the incident — you won't think clearly then
- ❌ Deploying without monitoring ready — you can't verify health, so you can't safely ship
- ❌ Ignoring business KPIs (only watching infra metrics) — "servers green but conversions dropped"
- ❌ Treating "deployed" as "done" — post-deploy verification is the actual completion

## Resources

For rollout strategy comparison, golden-signal baselines, rollback decision matrices, and changelog templates, consult **`references/release-runbook.md`**.
For generating a changelog from conventional commits, use **`scripts/generate-changelog.sh`**.
```

### ② 中文解读

**核心理念**：发布的运维半程——从"代码通过 Feature Release"到"上线生产并验证健康"。Feature Release 答"能不能发"——本技能答"怎么安全地发 + 发完怎么知道健康"。根治"部署即祈祷"。

**核心原则：安全发布、验证存活、预设备回滚**。每次发布必须有：**分阶段发布**（非 big-bang）、**发布后健康验证**（golden signals）、**部署前就定好的回滚预案**（事故中没法冷静思考）。回不动就不能安全发。

**8 步方法论**：
1. **发布前就绪**（承接）：Feature Release 给了 **SHIP**（6 门禁全过）/ Regression Acceptance 给了 **ACCEPTED**（无回归）/ Change Impact 风险分 + 通知消费方清单；缺任一→别发，回去
2. **回滚预案**（部署前定）：怎么撤销（revert commit / 重部署上一版 / 特性开关 off）？可逆吗（数据迁移可能不可逆——见 expand-then-contract）？回滚触发器（定指标阈值，非"感觉不好")？谁有权回滚（事故中别等开会）？**无干净回滚路径→别发，或用特性开关**
3. **分阶段发布策略**：特性开关（off→on，最安全，部署与发布解耦，可瞬间切关）/ canary（小流量部署，观察，再增 1%→10%→50%→100%）/ 分层（内网→beta→生产）/ 蓝绿（部署到空闲环境，切流量，旧版作即时回滚）/ big-bang（避免除非变更琐碎且完全可逆）；定义阶段间**hold gate**（哪些指标健康才能升流量）
4. **监控告警**（流量前）：**golden signals** 已仪表（延迟/流量/错误/饱和）；告警按 Step 2 回滚阈值设；仪表盘开/on-call 知会；日志级别合适（不过详不沉默错误）；监控没好→**部署阻塞**（没监控无法验健康）
5. **部署**：按 Step 3 策略执行；阶段间查 hold-gate 指标；任一 gate 失败→暂停/调查/回滚
6. **发布后健康验证**：流量进来后看 golden signals——延迟（不超基线退化）/ 错误（错误率正常带，无新尖峰）/ 流量（预期量到新代码）/ 饱和（CPU/内存/连接健康）/ 业务指标（功能 KPI 如转化/成功率如预期）；冒烟关键用户路径（复用 Regression Acceptance 冒烟集）；生产复检验收标准（可行时）
7. **回滚决策**（不健康时）：错误率超阈值 / 延迟退化超容忍 / 业务 KPI 走错 / 任何 P0 事故症状→执行预决回滚预案→验回滚生效→开始复盘
8. **沟通与记录**：通知消费方（来自 Change Impact）发布出去；发 changelog（从 conventional commits 自动生成）；回滚或有事故则安排复盘

**门禁**："已发布"仅当 rollout 到 100%（或目标）且 golden signals 稳且业务 KPI 在轨。发布中任何红信号→暂停/回滚。

**衔接**：Feature Release 提供 SHIP 决策；Regression Acceptance 提供冒烟集；Change Impact 提供通知消费方+风险分（定 rollout 规模）。

**坑**：无回滚预案 big-bang（部署即祈祷）/ 事故中定回滚标准（那时不清醒）/ 监控没好就部署（无法验健康就无法安全发）/ 只看 infra 忽略业务 KPI（"服务器绿但转化降"）/ 把"已部署"当"完成"（发布后验证才是真完成）。

### ③ 使用示例

**触发**：用户说"把这个功能灰度上线"或"上线前定个回滚预案"

**示例输出**：
```
## Release Ops — 退款功能上线

### Readiness: Feature Release=SHIP + Regression=ACCEPTED + 风险分 62/100(中)

### Rollback Plan (部署前定好)
- 方法: 特性开关 refund_v2 置 false
- 触发: 错误率>1% 持续 5min / 退款成功率<95%
- 负责人: @张三 (无需开会即可执行)
- 回滚耗时: <1min (切开关)

### Rollout Strategy: Canary
1% → 看15min → 10% → 看 → 50% → 看 → 100%
hold gate: 错误率<0.5% + 退款成功率>97%

### Monitoring: golden signals 仪表已开 + 告警阈值已设 + on-call 已知会

### Deploy: 1% 灰度中, gate 全绿, 准备升 10%

### Post-Deploy Health: 延迟正常, 错误0.2%, 退款成功率98.5% ✅

### Outcome: RELEASED ✅ (100% rollout, KPI 在轨)
```

**脚本**：`bash scripts/generate-changelog.sh v1.2.0 HEAD` 从 commits 生成 changelog。

---

## 13. Change Impact Analysis 变更影响分析

### ① SKILL.md 正文（英文原版，可直接加载）

```markdown
---
name: Change Impact Analysis
description: This skill should be used when the user asks to "what will this change affect", "impact analysis", "regression risk", "what depends on this", "blast radius", "downstream impact", "what tests to run after this change", "breaking change risk", "before I change this", or needs to assess what a code change touches, which consumers/tests/docs are affected, and what regression risk it introduces.
version: 0.1.0
---

# Change Impact Analysis Skill

Assess the **blast radius** of a code change **before/after** making it: which callers, dependencies, tests, data, configs, and docs are affected, and what regression risk it introduces. Reusable across the whole SDLC — feeds Pre-Merge Quality, Test Pipeline, Regression Acceptance, and Release Ops. Prevents "I changed one function and three services broke in prod."

## Core Principle: Change Is a Graph, Not a Diff

A diff shows what lines changed. But a change propagates along a **dependency graph** — callers of changed code, readers of changed data, consumers of changed contracts. This skill traces that graph so you know what to re-test and whom to notify, instead of discovering breakage in production.

## Methodology

### Step 1: Define the Change Surface
- What symbols/functions/types/endpoints are changing? (added / removed / modified signature / modified behavior)
- Classify the change kind:
  - **Additive** (new endpoint, new optional field) — low risk, usually non-breaking
  - **Modifying signature** (param added/removed, type changed) — breaking, high risk
  - **Modifying behavior** (same signature, different result) — silent breakage, highest risk
  - **Removing** (deleted symbol/field/endpoint) — breaking, must check all consumers
- The change kind sets the baseline risk level

### Step 2: Trace the Dependency Graph (blast radius)
For each changed symbol, find:
- **Direct callers**: who invokes this function/endpoint? (grep the codebase)
- **Transitive callers**: who calls the direct callers? (the blast radius can be deep)
- **Data consumers**: who reads the data/schema this change touches?
- **Contract consumers**: downstream services/clients that depend on the changed interface
- **External consumers**: other repos, mobile clients, third-party integrations (often invisible — flag unknowns)

### Step 3: Test Impact
- Which existing tests exercise the changed code? (must run these — regression)
- Which tests assert the **old** behavior that's now changing? (these will break intentionally — update, don't just delete)
- Which edge cases from Edge Case Hunting are now newly reachable?
- Output: a **must-run test set** + a **must-update test set**

### Step 4: Data & Config Impact
- Schema/migration involved? backward compatible? rollback path?
- Config changes (feature flags, env vars, thresholds)?
- Data backfill needed? can it run without downtime?

### Step 5: Documentation & Contract Impact
- API docs / OpenAPI need updating?
- Changelog entry needed (user-facing)?
- Consumers to notify (deprecation notices)?
- Monitoring/alerting to add or adjust?

### Step 6: Risk Score & Gate
Assess regression risk 0-100 based on: blast radius depth, number of consumers, whether change is behavior-modifying (silent), whether tests cover the changed paths.

## Output Format
\```
## Change Impact Analysis
### Change Surface: [symbols + change kind + baseline risk]
### Blast Radius: [N direct callers, M transitive, K data/contract consumers]
### Test Impact: [must-run set, must-update set, newly reachable edges]
### Data/Config: [migration? feature flag? backfill?]
### Docs/Notify: [api docs, changelog, consumers to notify]
### Regression Risk: [score/100 — Low/Medium/High]
### Recommendation: [PROCEED | PROCEED WITH FULL REGRESSION | HOLD — missing coverage]
\```

## Integration Points (where this feeds)
- **Pre-Merge Quality**: the must-run test set defines what the quality gate exercises
- **Test Pipeline**: blast radius drives which layers need re-running
- **Regression Acceptance**: this skill's output IS the regression acceptance scope
- **Release Ops**: consumers-to-notify + risk score drive the release checklist
- **Bug Resolution Stage 4**: reuse this for "what regressions to check"

## Pitfalls
- ❌ Treating a diff as the change — the diff is local; the impact is graph-wide
- ❌ Ignoring behavior-modifying changes (same signature, new result) — these break silently
- ❌ Forgetting external/invisible consumers (other repos, clients) — flag unknowns explicitly
- ❌ Deleting tests that fail after a behavior change without confirming they asserted the OLD (now-obsolete) behavior — distinguish "test is wrong now" from "test caught a real regression"

## Resources

For impact-category matrices, breaking-change taxonomy, and risk-scoring rubrics, consult **`references/impact-categories.md`**.
For automated tracing of callers and dependents across the codebase, use **`scripts/trace-impact.sh`**.
```

### ② 中文解读

**核心理念**：评估一次改动的**爆炸半径**——改动前/后评估：哪些调用方、依赖、测试、数据、配置、文档受影响，引入什么回归风险。全 SDLC 复用——喂给 Pre-Merge Quality、Test Pipeline、Regression Acceptance、Release Ops。根治"改一个函数三个服务生产崩"。

**核心原则：改动是图，不是 diff**。diff 显示改了哪几行；但改动沿**依赖图**传播——改了代码的调用方、改了数据的读取方、改了契约的消费方。本技能追这张图，让你知道重测什么、通知谁，而非在生产发现崩。

**6 步方法论**：
1. **定义改动面**：哪些符号/函数/类型/端点在变（新增/删除/改签名/改行为）？分类改动类型——**新增**（新端点/新可选字段，低风险通常非破坏）/ **改签名**（加删参、改类型，破坏高风险）/ **改行为**（签名同结果异，静默破坏，最高风险）/ **删除**（删符号/字段/端点，破坏必查所有消费方）；改动类型定基线风险
2. **追踪依赖图**（爆炸半径）：每改的符号找——**直接调用方**（谁调这函数/端点？grep）/ **传递调用方**（谁调直接调用方？爆炸半径可能很深）/ **数据消费方**（谁读这改动触及的数据/schema？）/ **契约消费方**（依赖改了接口的下游服务/客户端）/ **外部消费方**（其他 repo、移动端、第三方集成，常不可见——标记未知）
3. **测试影响**：哪些现有测试测了改的代码（必须跑——回归）？哪些测试断言**旧**-现改-行为（会故意失败——更新，别只删）？Edge Case Hunting 的哪些边界现在新可达？输出：**must-run 测试集** + **must-update 测试集**
4. **数据与配置影响**：涉及 schema/迁移？向后兼容？回滚路径？配置变更（特性开关/env/阈值）？需数据回填？能否无停机跑？
5. **文档与契约影响**：API 文档/OpenAPI 需更新？需 changelog 条目（用户面）？通知消费方（弃用通知）？加/调监控告警？
6. **风险评分与门禁**：基于爆炸半径深度、消费方数、是否行为修改（静默）、测试是否覆盖改的路径，评回归风险 0-100

**衔接**（喂给哪）：Pre-Merge Quality 的质量门按 must-run 集跑；Test Pipeline 按爆炸半径决定哪些层重跑；本技能输出即 Regression Acceptance 范围；Release Ops 按通知消费方+风险分定发布清单；Bug Resolution Stage 4 复用查哪些回归。

**坑**：把 diff 当改动（diff 是局部的，影响是图宽的）/ 忽略行为修改变更（签名同新结果，静默崩）/ 忘外部/不可见消费方（其他 repo、客户端）——明确标记未知 / 行为改动后删失败测试未确认它断言的是旧-现已过时-行为——区分"测试现在错"和"测试抓到真回归"。

### ③ 使用示例

**触发**：用户说"改这个方法会影响哪些地方"或"评估下这个改动的回归风险"

**示例输出**：
```
## Change Impact Analysis — 改 processRefund 签名加 reason 参数

### Change Surface: processRefund(amount, reason) — 签名修改(破坏) — 基线风险: 高

### Blast Radius (跑 trace-impact.sh)
- 直接调用方: 3 处 (handler, cron, admin-tool)
- 传递调用方: 财务报表服务(跨服务!)
- 契约消费方: 移动端 App (未知是否升级)

### Test Impact
- must-run: payment 包 12 个测试 + 财务报表 3 个集成测试
- must-update: test_refund_old_signature (断言旧签名→更新)

### Data/Config: 无迁移, reason 可选字段(向后兼容)

### Docs/Notify: OpenAPI 需更新 + 通知移动端团队

### Regression Risk: 72/100 (高 — 跨服务+移动端未知)

### Recommendation: PROCEED WITH FULL REGRESSION — 移动端先确认再上线
```

**脚本**：`bash scripts/trace-impact.sh processRefund src/` 追踪定义/调用方/测试/配置/文档。

---

# 三、6 个组合流水线/沉淀技能

> 组合技能 = 一次触发串起多个原子技能，带质量门禁（PASS/BLOCK、SHIP/HOLD、ACCEPTED/REJECTED）。body 里显式声明"调用了哪些原子技能，不修改它们"。

---

## 14. Pre-Merge Quality Pipeline 合并前质量门

### ① SKILL.md 正文（英文原版，可直接加载）

```markdown
---
name: Pre-Merge Quality Pipeline
description: This skill should be used when the user asks to "review before merge", "pre-merge check", "submit check", "quality gate", "before I merge this PR", "ready to merge", "final check before commit", or wants a combined review-edge-hunt-security pipeline run on a code change before merging.
version: 0.1.0
---

# Pre-Merge Quality Pipeline

A **combined** pipeline skill that runs three dependent stages in order on a code change before merging. Eliminates the need to manually invoke each skill — one trigger walks the full chain.

> **Atomic skills used (do NOT modify them)**: Code Review Checklist → Edge Case Hunting → Security Patterns

## Why Combined
These three stages have a natural dependency: you must first **find issues** (review), then **find boundary gaps** (edge hunt), then **scan for vulnerabilities** (security). Running them together on the same change gives a complete quality picture in one pass, with shared context (findings carry forward).

## Pipeline (ordered, dependent stages)

### Stage 1: Code Review Checklist
- **Goal**: find high-confidence (≥80) issues in the diff
- **Invoke**: Code Review Checklist skill
- **Focus**: correctness, null handling, logic errors, races, DRY, dead code
- **Output**: `findings[]` = `{severity, file:line, category, issue, impact, fix_hint}`
- **Gate**: list all Critical issues before proceeding

### Stage 2: Edge Case Hunting
- **Depends on**: Stage 1's risk surface (areas touched = areas needing boundary checks)
- **Goal**: find boundary/exception scenarios the change may have missed
- **Invoke**: Edge Case Hunting skill
- **Focus**: numeric/string/concurrency/time/external-dependency edges on the changed code
- **Output**: `edge_gaps[]` = `{scenario, impact, test_suggestion, priority}`
- **Merge**: critical edge gaps become additional findings

### Stage 3: Security Patterns
- **Depends on**: Stage 1's change scope + Stage 2's input boundaries
- **Goal**: scan for injection/auth/data-exposure vulnerabilities
- **Invoke**: Security Patterns skill
- **Focus**: 9 pattern pre-filters + OWASP classes on changed lines
- **Output**: `security_findings[]` = `{severity, file:line, vuln_class, vector, fix}`
- **Note**: security findings always Critical/High — block merge if present

## Quality Gate (merge decision)
Merge allowed only if ALL pass:
- No open Critical issues (any stage)
- No High security findings
- Edge case gaps at least documented (P0 ones must have tests)

## Output Format
\```
## Pre-Merge Quality Report
### Stage 1 — Review: [N critical, M major]
### Stage 2 — Edge Cases: [K gaps, L P0]
### Stage 3 — Security: [clean | N vulnerabilities]
### Gate: [PASS | BLOCK — reasons]
\```

## Notes
- Run on `git diff` scope (changed files only) — not the whole repo
- If Stage 1 finds no Critical, still run Stage 2 & 3 (they catch different issues)
- Do not auto-fix here — this pipeline is for finding; fixing is a separate flow
```

### ② 中文解读

**核心理念**：合并前一键跑 Review → Edge Hunt → Security 三阶段，给 PASS/BLOCK。轻量版，只做"发现"不做修复。一次触发走全链，免手动逐个调。

**调用的原子技能（不修改它们）**：Code Review Checklist → Edge Case Hunting → Security Patterns。

**为何组合**：三阶段自然依赖——先**发现问题**（review）、再**找边界缺口**（边界猎杀）、再**扫漏洞**（安全）。同改动一起跑给完整质量画像，上下文共享（发现前传）。

**3 阶段（有序依赖）**：
1. **Code Review Checklist**：找 diff 中 ≥80 置信度问题（正确性/null/逻辑错误/竞态/DRY/死代码）；门禁：列出所有 Critical 再继续
2. **Edge Case Hunting**（依赖 Stage 1 风险面）：找改动可能漏的边界/异常场景（数值/字符串/并发/时间/外部依赖边界）；critical 边界缺口并入发现
3. **Security Patterns**（依赖 Stage 1 改动范围 + Stage 2 输入边界）：扫注入/认证/数据泄露漏洞（9 模式预筛 + OWASP 类扫改动行）；安全发现总是 Critical/High——有则阻塞合并

**质量门禁（合并决策）**：无未解决 Critical（任一阶段）+ 无 High 安全发现 + 边界缺口至少记录（P0 必须有测试）→ PASS。

**注意**：只跑 `git diff` 范围（改动文件）非全仓；Stage 1 无 Critical 仍跑 Stage 2&3（抓不同问题）；这里不自动修复——本流水线是发现，修复是单独流程。

### ③ 使用示例

**触发**：用户说"这个 PR 合并前过一下质量门"或"提交前最终检查"

**示例输出**：
```
## Pre-Merge Quality Report

### Stage 1 — Review: 1 critical, 2 major
- [Critical] refund.go:42 空指针未处理
- [Major] query.go:88 SQL 拼接
- [Major] 重复逻辑 DRY

### Stage 2 — Edge Cases: 3 gaps, 2 P0
- [P0] 并发退款无锁 → 建议加幂等键测试
- [P0] 金额=0 崩溃 → 加校验测试
- [P1] Unicode 用户名

### Stage 3 — Security: 1 vulnerability
- [High] SQL 注入 (query.go:88)

### Gate: BLOCK — 1 critical + 1 high security, 2 P0 边界无测试
先修这些再合并
```

---

## 15. Bug Resolution Pipeline bug 闭环修复

### ① SKILL.md 正文（英文原版，可直接加载）

```markdown
---
name: Bug Resolution Pipeline
description: This skill should be used when the user asks to "fix this bug completely", "bug resolution", "debug and fix", "root cause and fix", "investigate and resolve", "end-to-end bug fix", or wants a combined locate-fix-review-verify closed loop for a bug rather than just patching symptoms.
version: 0.1.0
---

# Bug Resolution Pipeline

A **combined** pipeline skill that resolves a bug end-to-end in a closed loop: locate root cause → fix → review the fix → verify. Eliminates "patch the symptom and move on."

> **Atomic skills used (do NOT modify them)**: Bug Hunting → (fix) → Code Review Checklist → Test Strategy

## Why Combined
A bug is only truly "resolved" when the root cause is fixed AND the fix is verified AND it introduces no regression. Patching symptoms (Step fix only) guarantees recurrence. This pipeline forces the full closed loop: locate → fix → review → verify, with carry-forward of root cause and edge cases so the fix addresses all triggers.

## Pipeline (ordered, dependent stages)

### Stage 1: Bug Hunting — Locate Root Cause
- **Goal**: reproduce, trace, find root cause with confidence ≥80
- **Invoke**: Bug Hunting skill
- **Actions**:
  - Reproduce (exact error + conditions)
  - Trace reverse call chain + data flow
  - Root cause analysis (what invariant is broken?)
  - **Find ALL edge cases and hidden triggers** (not just the reported one)
- **Output**: `analysis` = {error_point, call_chain, root_cause, confidence, edge_cases[], fix_strategy}
- **Gate**: confidence ≥80 before fixing; if <80, gather more evidence

### Stage 2: Fix Root Cause (minimal, targeted)
- **Depends on**: Stage 1's root cause + edge cases
- **Goal**: apply minimal root-cause fix addressing ALL triggers
- **Invoke**: Bug Hunting's fix methodology (5-step, Step 4)
- **Rules**:
  - Fix the root cause, NOT the symptom
  - Address ALL edge cases from Stage 1
  - Keep it minimal — no refactoring creep
  - Work in isolated scope (worktree if concurrent changes exist)
- **Output**: `patch` = {files_changed, diff, edge_cases_addressed[]}

### Stage 3: Code Review Checklist — Review the Fix
- **Depends on**: Stage 2's patch
- **Goal**: ensure the fix introduces no new issue
- **Invoke**: Code Review Checklist skill
- **Focus**: review the DIFF of the fix (not the whole file)
  - Does the fix break existing behavior?
  - Are there edge cases the fix missed?
  - Is the fix minimal and correct?
- **Output**: `review_findings[]` = {severity, file:line, issue}
- **Gate**: no Critical review findings before verifying

### Stage 4: Test Strategy — Verify + Regression
- **Depends on**: Stage 1's edge cases + Stage 2's patch
- **Goal**: verify the fix works AND check for regressions
- **Invoke**: Test Strategy skill
- **Actions**:
  - Run existing tests relevant to the fix
  - Add tests for the bug's reproduction case
  - Add tests for ALL edge cases from Stage 1
  - Run regression check (dependents of changed code)
- **Output**: `verification` = {tests_run, pass/fail, new_tests_added, regressions_found}
- **Gate**: all tests pass, no regressions

## Closed-Loop Decision
Bug RESOLVED only when ALL gates pass:
- Stage 1: confidence ≥80 (root cause found)
- Stage 2: patch addresses all edge cases
- Stage 3: no Critical review findings
- Stage 4: tests pass, no regressions

If any gate fails, **loop back** to the appropriate stage (e.g., review finds new issue → back to fix; verify fails → back to fix). Cap at 3 iterations to avoid infinite loop.

## Output Format
\```
## Bug Resolution Report
### Stage 1 — Root Cause: [confidence X/100, N edge cases]
### Stage 2 — Fix: [M files, addresses N edge cases]
### Stage 3 — Review: [clean | K findings]
### Stage 4 — Verify: [P tests, no regressions | Q regressions]
### Outcome: [RESOLVED | NEEDS MORE WORK — stage to revisit]
\```

## Notes
- Never skip Stage 1 (locate) — fixing without root cause = symptom patch
- Stage 3 reviews the fix DIFF specifically, not unrelated code
- If confidence <80 at Stage 1, do not proceed — gather more evidence first
- The 3-iteration cap prevents infinite fix-review-verify loops
```

### ② 中文解读

**核心理念**：定位 → 修复 → 审查修复 → 验证回归的闭环，**杜绝"打补丁就完事"**。根因修了且验证了且无回归才算真"解决"。只修症状保证复发。强制全闭环：定位→修→审→验，根因和边界前传，让修复覆盖所有触发。

**调用的原子技能（不修改）**：Bug Hunting →（修复）→ Code Review Checklist → Test Strategy。

**4 阶段（有序依赖）**：
1. **Bug Hunting 定位根因**：复现、追踪、置信度≥80 找根因；动作——复现（精确错误+条件）、反向追踪调用链+数据流、根因分析（什么不变量被破坏？）、**找所有边界和隐藏触发**（非只报的那个）；门禁：置信度≥80 才修，<80 收集更多证据
2. **修根因**（最小精准，依赖 Stage 1 根因+边界）：最小根因修复覆盖**所有**触发；规则——修根因非症状、覆盖 Stage 1 所有边界、最小不重构蔓延、隔离范围（并发改动用 worktree）
3. **Code Review Checklist 审修复**（依赖 Stage 2 patch）：确保修复不引入新问题；审修复的 DIFF（非整文件）——修复破坏既有行为？漏了边界？最小正确？门禁：验证前无 Critical 审查发现
4. **Test Strategy 验证+回归**（依赖 Stage 1 边界 + Stage 2 patch）：验证修复有效且查回归；跑相关既有测试 + 加 bug 复现 case 测试 + 加 Stage 1 所有边界测试 + 跑回归检查（改代码的依赖方）；门禁：全过无回归

**闭环决策**：4 门禁全过=RESOLVED——Stage 1 置信度≥80 / Stage 2 patch 覆盖所有边界 / Stage 3 无 Critical 审查发现 / Stage 4 测试过无回归；任一失败→**回退**到对应阶段（审查发现新问题→回修；验证失败→回修）；上限 3 次避免死循环。

**注意**：绝不跳 Stage 1（定位）——无根因修=打补丁；Stage 3 只审 fix 的 DIFF 非无关代码；Stage 1 置信度<80 不往下——先收集证据；3 次上限防无限修-审-验循环。

### ③ 使用示例

**触发**：用户说"这个 bug 帮我彻底修了"或"端到端修一下这个崩溃"

**示例输出**：
```
## Bug Resolution Report

### Stage 1 — Root Cause: confidence 85/100, 3 edge cases
- 根因: 假设网关总在5s响应 (不变量被破坏)
- 边界: 网络抖动/网关高负载/重试风暴

### Stage 2 — Fix: 2 files, addresses 3 edge cases
- 加 context 超时 + 重试上限(指数退避) + 幂等键

### Stage 3 — Review: clean
- 审 fix DIFF, 无新问题

### Stage 4 — Verify: 15 tests, no regressions
- 新增网关超时测试 + 3 边界测试, 全过

### Outcome: RESOLVED ✅
```

---

## 16. Test Pipeline 完整测试流水线

### ① SKILL.md 正文（英文原版，可直接加载）

```markdown
---
name: Test Pipeline
description: This skill should be used when the user asks to "run full tests", "complete testing", "test pipeline", "test this feature end-to-end", "comprehensive testing", "design and run all tests", or wants a combined strategy-unit-acceptance-integration-edge testing flow for a feature or module.
version: 0.1.0
---

# Test Pipeline

A **combined** pipeline skill that designs and runs the full test pyramid in dependency order. One trigger walks from strategy → unit → acceptance → integration → edge cases.

> **Atomic skills used (do NOT modify them)**: Test Strategy → Acceptance Testing → Integration Testing → Edge Case Hunting

## Why Combined
Testing has a strict dependency: you must **plan the strategy** before writing anything (to avoid gaps), then build **unit** (foundation), then **acceptance** (business), then **integration** (wiring), then **edge cases** (hardening). Running them together ensures each layer builds on the previous one's context, with no coverage gaps between layers.

## Pipeline (ordered, dependent stages)

### Stage 1: Test Strategy
- **Goal**: design the testing approach before writing any test
- **Invoke**: Test Strategy skill
- **Actions**:
  - Classify target (pure/stateful/async/IO)
  - Select test categories (unit/integration/property/edge/error)
  - Assign P0-P3 priorities
  - Set coverage targets (line ≥80%, branch ≥70%)
- **Output**: `strategy` = {categories, priority_matrix, coverage_targets}
- **Gate**: user confirms strategy before generation

### Stage 2: Unit Tests (from strategy's P0/P1)
- **Depends on**: Stage 1's priority matrix
- **Goal**: generate P0/P1 unit tests covering critical paths and error handling
- **Invoke**: Test Strategy's generation guidance + Test Pattern Library
- **Output**: `unit_tests[]` = {file, cases}
- **Run**: execute unit tests, measure coverage

### Stage 3: Acceptance Testing
- **Depends on**: Stage 1's target + Stage 2's unit coverage
- **Goal**: verify business requirements via BDD scenarios
- **Invoke**: Acceptance Testing skill
- **Actions**:
  - Extract acceptance criteria (Given/When/Then)
  - Map user stories and business flows
  - Generate BDD `.feature` files
- **Output**: `acceptance_tests[]` = {feature, scenarios}

### Stage 4: Integration Testing
- **Depends on**: Stage 1's dependencies map + Stage 2/3 coverage
- **Goal**: test multi-component interactions and service wiring
- **Invoke**: Integration Testing skill
- **Actions**:
  - Decide dependency strategy (real/mock/fake per dependency type)
  - Write contract tests (Consumer-Driven Contracts)
  - Run with testcontainers/compose for real dependencies
- **Output**: `integration_tests[]` = {suite, contract_files}

### Stage 5: Edge Case Hunting
- **Depends on**: all prior stages (find what's still missing)
- **Goal**: hunt for boundary/exception gaps not covered
- **Invoke**: Edge Case Hunting skill
- **Focus**: numeric/string/concurrency/state/environment edges
- **Output**: `edge_gaps[]` + `additional_tests[]`

## Quality Gate (done decision)
Pipeline complete when ALL pass:
- Strategy confirmed (Stage 1)
- Unit coverage meets target (Stage 2)
- Acceptance scenarios pass (Stage 3)
- Integration tests green, contracts verified (Stage 4)
- Edge gaps either tested or documented as accepted (Stage 5)

## Output Format
\```
## Test Pipeline Report
### Stage 1 — Strategy: [confirmed, targets set]
### Stage 2 — Unit: [N cases, X% line / Y% branch]
### Stage 3 — Acceptance: [M scenarios, P pass]
### Stage 4 — Integration: [K suites, contracts OK]
### Stage 5 — Edge: [L gaps found, J tested]
### Gate: [COMPLETE | INCOMPLETE — missing stages]
\```

## Notes
- Stage 1 must run first — never skip strategy
- Stages 2-5 build on Stage 1's targets
- If a stage fails its gate, fix before advancing (don't skip ahead)
- For pure functions, Stage 4 may be N/A — document that explicitly
```

### ② 中文解读

**核心理念**：按测试金字塔依赖顺序设计并跑完整测试——策略→单元→验收→集成→边界。一次触发走全程。

**调用的原子技能（不修改）**：Test Strategy → Acceptance Testing → Integration Testing → Edge Case Hunting。

**为何组合**：测试严格依赖——写任何东西前**规划策略**（避免缺口）、再建**单元**（基础）、再**验收**（业务）、再**集成**（接线）、再**边界**（硬化）。一起跑确保每层基于上层上下文，无层间覆盖缺口。

**5 阶段（有序依赖）**：
1. **Test Strategy**：写测试前设计方法；分类目标（纯/有状态/异步/IO）、选类别（单元/集成/属性/边界/错误）、分 P0-P3、设覆盖率目标（行≥80% 分支≥70%）；门禁：用户确认策略才生成
2. **单元测试**（按策略 P0/P1，依赖 Stage 1 优先级矩阵）：生成 P0/P1 单元测试覆盖关键路径和错误处理；执行测覆盖
3. **Acceptance Testing**（依赖 Stage 1 目标 + Stage 2 单元覆盖）：用 BDD 场景验证业务需求；提取验收标准、映射用户故事业务流、生成 BDD .feature 文件
4. **Integration Testing**（依赖 Stage 1 依赖图 + Stage 2/3 覆盖）：测多组件交互和服务接线；定依赖策略（每依赖 real/mock/fake）、写契约测试（消费方驱动契约）、用 testcontainers/compose 跑真实依赖
5. **Edge Case Hunting**（依赖所有前置，找还漏的）：猎杀未覆盖边界/异常缺口（数值/字符串/并发/状态/环境边界）

**质量门禁（完成决策）**：策略确认 + 单元覆盖达标 + 验收场景过 + 集成绿契约验过 + 边界缺口测试或记录接受 → COMPLETE。

**注意**：Stage 1 必先跑（绝不跳策略）；Stage 2-5 基于 Stage 1 目标；阶段失败门禁先修再推进（别跳过）；纯函数 Stage 4 可能 N/A——明确记录。

### ③ 使用示例

**触发**：用户说"完整测试一下退款功能"或"端到端补齐测试"

**示例输出**：
```
## Test Pipeline Report — 退款功能

### Stage 1 — Strategy: confirmed, targets(行≥80% 分支≥70%)
### Stage 2 — Unit: 18 cases, 84% line / 73% branch
### Stage 3 — Acceptance: 5 scenarios, 5 pass (BDD .feature 生成)
### Stage 4 — Integration: 3 suites green, 契约(支付)验证 OK
### Stage 5 — Edge: 4 gaps found, 2 P0 已加测试, 2 P2 记录
### Gate: COMPLETE ✅
```

---

## 17. Feature Release Pipeline 功能发布流水线

### ① SKILL.md 正文（英文原版，可直接加载）

```markdown
---
name: Feature Release Pipeline
description: This skill should be used when the user asks to "release a feature", "ship this feature", "feature launch", "go-live checklist", "pre-release checks", "deliver this feature end-to-end", or wants a combined release pipeline covering review, unit testing, acceptance, integration, edge cases, and security for a feature ready to ship.
version: 0.1.0
---

# Feature Release Pipeline

A **combined** pipeline skill that walks a feature from development-complete to production-ready in one trigger: review → unit → acceptance → integration → edge cases → security. The complete go-live checklist.

> **Atomic skills used (do NOT modify them)**: Code Review Checklist → Test Strategy → Acceptance Testing → Integration Testing → Edge Case Hunting → Security Patterns

## Why Combined
A feature is only "shippable" when it passes the full quality pyramid AND security. Each stage catches a different class of issue that others miss — skipping any risks production incidents. This pipeline runs them in dependency order with shared context (the feature's risk surface), so you get a single go/no-go answer instead of six disconnected reports.

## Pipeline (ordered, dependent stages)

### Stage 1: Code Review Checklist
- **Goal**: find high-confidence (≥80) issues in the feature's code
- **Invoke**: Code Review Checklist skill
- **Focus**: correctness, null handling, logic, races, DRY, conventions, test coverage of new behavior
- **Output**: `review_findings[]`
- **Gate**: resolve Critical before advancing

### Stage 2: Test Strategy — Unit Tests
- **Depends on**: Stage 1's coverage gaps
- **Goal**: design strategy + generate P0/P1 unit tests
- **Invoke**: Test Strategy skill
- **Actions**: classify target, select categories, set coverage targets, generate + run unit tests
- **Output**: `unit_coverage` = {tests, line%, branch%}
- **Gate**: line ≥80%, branch ≥70% for P0/P1

### Stage 3: Acceptance Testing
- **Depends on**: feature requirements + Stage 2 coverage
- **Goal**: verify business requirements are met
- **Invoke**: Acceptance Testing skill
- **Actions**: extract acceptance criteria (Given/When/Then), map user stories, generate BDD
- **Output**: `acceptance` = {scenarios, pass}
- **Gate**: all acceptance scenarios pass

### Stage 4: Integration Testing
- **Depends on**: feature's external dependencies + Stage 2/3
- **Goal**: test service/component wiring
- **Invoke**: Integration Testing skill
- **Actions**: decide dependency strategy, write contract tests, run with real deps
- **Output**: `integration` = {suites, contracts}
- **Gate**: integration green, contracts verified

### Stage 5: Edge Case Hunting
- **Depends on**: all prior stages (what's still missing)
- **Goal**: hunt boundary/exception gaps
- **Invoke**: Edge Case Hunting skill
- **Output**: `edge_gaps[]` + tests for P0 gaps
- **Gate**: P0 edge cases tested

### Stage 6: Security Patterns
- **Depends on**: feature's input boundaries + all prior stages
- **Goal**: scan for vulnerabilities (the change touches user input? auth? money?)
- **Invoke**: Security Patterns skill
- **Actions**: 9 pattern pre-filters + OWASP classes
- **Output**: `security_findings[]`
- **Gate**: no Critical/High security findings

## Go/No-Go Decision (release)
**SHIP** only if ALL gates pass:
- Stage 1: no open Critical review issues
- Stage 2: unit coverage meets target
- Stage 3: acceptance scenarios pass
- Stage 4: integration green, contracts OK
- Stage 5: P0 edge cases covered
- Stage 6: no Critical/High security findings

**HOLD** if any gate fails — report which stage blocked and what's needed.

## Output Format
\```
## Feature Release Report
### Stage 1 — Review:      [clean | N critical]
### Stage 2 — Unit:        [X% line / Y% branch]
### Stage 3 — Acceptance:  [M scenarios pass]
### Stage 4 — Integration: [K suites green]
### Stage 5 — Edge:        [L gaps, P0 covered]
### Stage 6 — Security:    [clean | N findings]
### Decision: [SHIP ✅ | HOLD ❌ — blocked stages]
\```

## Notes
- Run on the feature's full change scope (all commits in the feature branch)
- Stages run in order; a stage's gate failure should be fixed before advancing
- For small features, some stages may be N/A — document explicitly (e.g., "Stage 4 N/A: no external dependencies")
- This pipeline is the superset — for just-pre-merge use the lighter Pre-Merge Quality Pipeline
```

### ② 中文解读

**核心理念**：开发完成 → 可上线的完整 go-live 清单，6 阶段全跑，给 SHIP/HOLD。最重量级发布前检查。

**调用的原子技能（不修改）**：Code Review Checklist → Test Strategy → Acceptance Testing → Integration Testing → Edge Case Hunting → Security Patterns。

**为何组合**：功能只有通过完整质量金字塔**且**安全才"可发"。每阶段抓别阶段抓不到的不同类问题——跳任一都有生产事故风险。按依赖顺序跑，共享上下文（功能风险面），给单个 go/no-go 答案而非六份互不相连报告。

**6 阶段（有序依赖）**：
1. **Code Review Checklist**：找功能代码 ≥80 问题（正确性/null/逻辑/竞态/DRY/规范/新行为测试覆盖）；门禁：解决 Critical 再推进
2. **Test Strategy 单元**（依赖 Stage 1 覆盖缺口）：设计策略+生成 P0/P1 单元测试；门禁：P0/P1 行≥80% 分支≥70%
3. **Acceptance Testing**（依赖功能需求 + Stage 2 覆盖）：验证业务需求达标；提取验收标准、映射用户故事、生成 BDD；门禁：所有验收场景过
4. **Integration Testing**（依赖功能外部依赖 + Stage 2/3）：测服务/组件接线；定依赖策略、写契约测试、用真实依赖跑；门禁：集成绿契约验过
5. **Edge Case Hunting**（依赖所有前置，找还漏的）：猎杀边界/异常缺口；门禁：P0 边界有测试
6. **Security Patterns**（依赖功能输入边界 + 所有前置）：扫漏洞（改动触用户输入？认证？钱？）；9 模式预筛+OWASP；门禁：无 Critical/High 安全发现

**Go/No-Go 决策**：**SHIP** 仅当 6 门禁全过——无未解决 Critical 审查 + 单元覆盖达标 + 验收场景过 + 集成绿契约 OK + P0 边界覆盖 + 无 Critical/High 安全。**HOLD** 若任一失败——报哪个阶段阻塞及需要什么。

**注意**：跑功能分支全部改动范围（所有 commits）；阶段有序，门禁失败先修再推进；小功能部分阶段可 N/A——明确记录（如"Stage 4 N/A：无外部依赖"）；本流水线是超集——只合并前用更轻的 Pre-Merge Quality Pipeline。

### ③ 使用示例

**触发**：用户说"这个功能能上线吗"或"做个 go-live 检查"

**示例输出**：
```
## Feature Release Report — 退款功能

### Stage 1 — Review: clean
### Stage 2 — Unit: 84% line / 73% branch
### Stage 3 — Acceptance: 5 scenarios pass
### Stage 4 — Integration: 3 suites green, 契约 OK
### Stage 5 — Edge: 4 gaps, 2 P0 covered
### Stage 6 — Security: clean
### Decision: SHIP ✅ (6 门禁全过, 可进 Release Ops)
```

---

## 18. SDLC Orchestrator 全流程主编排器

### ① SKILL.md 正文（英文原版，可直接加载）

```markdown
---
name: SDLC Orchestrator
description: This skill should be used when the user asks to "take this from requirement to production", "full lifecycle", "end to end", "walk the whole SDLC", "ship this feature completely", "from spec to prod", "run the whole pipeline", "I have a requirement, build and ship it", or wants a single trigger to walk a feature all the way from requirement analysis through design, implementation, review, testing, regression, and release — the master orchestrator over all other skills.
version: 0.1.0
---

# SDLC Orchestrator Skill

A **combined** master pipeline that walks a feature from raw requirement all the way to production release in one trigger. The superset of every other pipeline — starts where Requirement Analysis starts, ends where Release Ops ends. One trigger, one SHIP-TO-PROD answer, no manual stage-hopping.

> **Skills orchestrated (do NOT modify them)**: Requirement Analysis → Design & API Design → Implementation Guide → Pre-Merge Quality → Test Pipeline → Bug Resolution (if issues) → Regression Acceptance → Release Ops. Change Impact Analysis runs as a shared undercurrent at every stage that touches code.

## Why Combined
A feature only truly ships when it survives the **entire** chain: right requirement → right design → right implementation → clean review → full tests → no regressions → safe release. Each stage gates the next, and context (acceptance criteria, contract, impact scope) carries forward so no stage re-derives what an earlier stage settled. This orchestrator encodes that chain so you get one go/no-go answer instead of eight disconnected reports.

## Pipeline (ordered, dependent stages)

### Stage 1: Requirement Analysis — What & Why
- **Goal**: decompose requirement, surface ambiguity, acceptance criteria upfront
- **Invoke**: Requirement Analysis skill
- **Output**: stories, clarification backlog, acceptance criteria (Given/When/Then), impact scope, DoD
- **Gate**: all critical clarifications resolved, acceptance criteria written

### Stage 2: Design & API Design — How
- **Depends on**: Stage 1 acceptance criteria + impact scope
- **Goal**: contract-first API + data model + ADRs + adversarial design review
- **Invoke**: Design & API Design skill
- **Output**: API contract, data model, ADRs, design review verdict
- **Gate**: DESIGN APPROVED, contract satisfies all acceptance criteria

### Stage 3: Implementation Guide — Build
- **Depends on**: Stage 2 contract + Stage 1 acceptance criteria
- **Goal**: TDD red-green-refactor, implement to contract, small commits
- **Invoke**: Implementation Guide skill
- **Output**: implemented code + tests + self-check green
- **Gate**: every acceptance criterion has a passing test, contract exact, lint clean

### Stage 4: Pre-Merge Quality — Review Gate
- **Depends on**: Stage 3 implementation
- **Goal**: review diff → edge hunt → security scan
- **Invoke**: Pre-Merge Quality Pipeline skill
- **Output**: review findings, edge gaps, security findings
- **Gate**: no Critical issues, no High security findings, P0 edges covered

### Stage 5: Test Pipeline — Full Test Pyramid
- **Depends on**: Stage 3/4 coverage
- **Goal**: strategy → unit → acceptance → integration → edge
- **Invoke**: Test Pipeline skill
- **Output**: coverage %, acceptance scenarios, integration suites, edge tests
- **Gate**: unit coverage met, acceptance pass, integration green, edges covered

### Stage 5b: Bug Resolution (conditional, loop)
- **Triggers**: Stage 4/5 finds a bug, or any gate fails on a defect
- **Goal**: locate → fix → review fix → verify (closed loop)
- **Invoke**: Bug Resolution Pipeline skill
- **Loop**: up to 3 iterations; on resolve, return to the stage that found it

### Stage 6: Regression Acceptance — Nothing Broke
- **Depends on**: Stage 3-5 changes + Change Impact Analysis must-run set
- **Goal**: verify change works + blast radius clean + acceptance criteria still hold
- **Invoke**: Regression Acceptance skill
- **Output**: regression verdict (must-run green, smoke pass, acceptance re-check)
- **Gate**: ACCEPTED — no regressions, prior acceptance scenarios still pass

### Stage 7: Release Ops — Ship Safely
- **Depends on**: Stage 1-6 all gated green
- **Goal**: staged rollout + monitoring + post-deploy health + rollback plan
- **Invoke**: Release Ops skill
- **Output**: rollback plan, rollout stages, post-deploy health, outcome
- **Gate**: RELEASED — rollout complete, golden signals stable, KPIs on track

## Shared Undercurrent: Change Impact Analysis
At every stage touching code (3, 4, 5, 6, 7), Change Impact Analysis provides:
- The must-run test set (Stage 4/5/6)
- The blast radius (Stage 6 regression scope)
- The consumers-to-notify + risk score (Stage 7 rollout sizing)
Run it once after Stage 3 (first code change) and refresh as scope grows.

## Ship-to-Prod Decision
**SHIP TO PROD** only when ALL stages pass their gates:
- Requirement: clarified, acceptance criteria written
- Design: approved, contract complete
- Implementation: TDD, contract exact, self-check green
- Pre-Merge: no Critical/High issues
- Test Pipeline: coverage + acceptance + integration + edge all green
- Regression: ACCEPTED, no regressions
- Release Ops: released, healthy, KPIs on track

**HOLD** if any gate fails — report which stage blocked and what's needed.

## Output Format
\```
## SDLC Orchestrator — Feature: <name>
### Stage 1 — Requirement: [clarified, N acceptance criteria]
### Stage 2 — Design:      [APPROVED, contract + N ADRs]
### Stage 3 — Implementation: [TDD, tests green, lint clean]
### Stage 4 — Pre-Merge:   [clean | N critical — BLOCKED]
### Stage 5 — Test Pipeline: [X% line, acceptance pass, integration green]
### Stage 5b — Bug Resolution: [N bugs resolved | none]
### Stage 6 — Regression:  [ACCEPTED | REJECTED]
### Stage 7 — Release Ops: [RELEASED ✅ | ROLLED BACK]
### Decision: [SHIP TO PROD ✅ | HOLD ❌ — blocked stage + reason]
\```

## Notes
- This is the superset — for a partial need, invoke the specific skill directly (e.g., just-pre-merge use Pre-Merge Quality)
- Stages run in order; a gate failure should be resolved before advancing
- For small changes, some stages may be N/A — document explicitly (e.g., "Stage 2 N/A: config-only change")
- Change Impact Analysis runs as context, not a numbered stage — invoke it as needed
- Bug Resolution (5b) is conditional — only when defects surface

## Resources

For the full orchestration flow, stage handoff contracts, and skip/N/A decision rules, consult **`references/orchestration-flow.md`**.
For printing the pipeline as a tracked checklist, use **`scripts/pipeline-checklist.sh`**.
```

### ② 中文解读

**核心理念**：**主编排器**——一次触发把功能从原始需求一路走到生产发布。所有流水线的超集，起点 Requirement Analysis，终点 Release Ops。一个触发，一个 SHIP-TO-PROD 答案，无需人工跳阶段。

**编排的技能（不修改）**：Requirement Analysis → Design & API Design → Implementation Guide → Pre-Merge Quality → Test Pipeline → Bug Resolution（如需）→ Regression Acceptance → Release Ops。Change Impact Analysis 作为横切暗流在每个动代码的阶段运行。

**为何组合**：功能只有走完**整条链**才算真上线：对的需求→对的设计→对的实现→干净审核→全测试→无回归→安全发布。每阶段门禁下一段，上下文（验收标准/契约/影响范围）前传，无需某阶段重推导早前阶段已定的。本编排器编码这条链，给单个 go/no-go 答案而非八份互不相连报告。

**8 阶段（有序依赖）**：
1. **Requirement Analysis**（需求：What & Why）：拆解需求、逼出歧义、验收标准前置；门禁：所有关键澄清解决、验收标准写好
2. **Design & API Design**（设计：How，依赖 Stage 1 验收标准+影响范围）：契约优先 API+数据模型+ADR+对抗设计评审；门禁：DESIGN APPROVED，契约满足所有验收标准
3. **Implementation Guide**（开发：Build，依赖 Stage 2 契约+Stage 1 验收标准）：TDD 红绿重构、按契约实现、小步提交；门禁：每验收标准有过测、契约精确、lint 干净
4. **Pre-Merge Quality**（审核门，依赖 Stage 3 实现）：review diff→边界猎杀→安全扫；门禁：无 Critical、无 High 安全、P0 边界覆盖
5. **Test Pipeline**（全测试金字塔，依赖 Stage 3/4 覆盖）：策略→单元→验收→集成→边界；门禁：单元覆盖达标、验收过、集成绿、边界覆盖
5b. **Bug Resolution**（条件循环）：Stage 4/5 发现 bug 或门禁因缺陷失败时触发；定位→修→审→验闭环；上限 3 次，解决后回到发现它的阶段
6. **Regression Acceptance**（回归：Nothing Broke，依赖 Stage 3-5 改动+Change Impact must-run 集）：验证改动有效+爆炸半径干净+验收标准仍成立；门禁：ACCEPTED——无回归、之前验收场景仍过
7. **Release Ops**（发布：Ship Safely，依赖 Stage 1-6 全绿）：分阶段发布+监控+发布后健康+回滚预案；门禁：RELEASED——rollout 完、golden signals 稳、KPI 在轨

**横切暗流：Change Impact Analysis**——每个动代码的阶段（3/4/5/6/7）提供 must-run 测试集（Stage 4/5/6）、爆炸半径（Stage 6 回归范围）、通知消费方+风险分（Stage 7 rollout 规模）。Stage 3 后跑一次（首次改代码），范围扩大时刷新。

**SHIP-TO-PROD 决策**：仅当所有阶段门禁全过——需求澄清验收标准写好 + 设计批准契约完整 + 实现 TDD 契约精确自检绿 + Pre-Merge 无 Critical/High + 测试流水线覆盖验收集成边界全绿 + 回归 ACCEPTED 无回归 + 发布运维已发布健康 KPI 在轨。**HOLD** 若任一失败——报哪个阶段阻塞及需要什么。

**注意**：本编排器是超集——部分需求用具体技能更快（只 pre-merge 用 Pre-Merge Quality）；阶段有序，门禁失败先解决再推进；小改动部分阶段可 N/A——明确记录（如"Stage 2 N/A：仅配置变更"）；Change Impact 作上下文非编号阶段——按需调用；Bug Resolution（5b）条件性——仅缺陷浮现时。

### ③ 使用示例

**触发**：用户说"把这个退款功能从需求做到上线"或"端到端交付这个功能"

**示例输出**：
```
## SDLC Orchestrator — Feature: 退款功能

### Stage 1 — Requirement: clarified, 3 acceptance criteria
### Stage 2 — Design: APPROVED, contract + 1 ADR
### Stage 3 — Implementation: TDD, tests green, lint clean
### Stage 4 — Pre-Merge: clean
### Stage 5 — Test Pipeline: 84% line, acceptance pass, integration green
### Stage 5b — Bug Resolution: 1 bug resolved (网关超时)
### Stage 6 — Regression: ACCEPTED, no regressions
### Stage 7 — Release Ops: RELEASED ✅ (canary 100%, KPI 在轨)
### Decision: SHIP TO PROD ✅
```

**脚本**：`bash scripts/pipeline-checklist.sh "退款功能"` 打印 8 阶段可跟踪清单。

---

## 19. Postmortem & Tech Debt 复盘与技术债

### ① SKILL.md 正文（英文原版，可直接加载）

```markdown
---
name: Postmortem & Tech Debt
description: This skill should be used when the user asks to "write a postmortem", "incident retrospective", "what went wrong", "root cause of incident", "5 whys", "lessons learned", "track tech debt", "log technical debt", "prioritize tech debt", "code smell inventory", "should we refactor this", "when do we pay down debt", or mentions incident analysis, blameless postmortem, tech debt registry, or knowledge sinking after a bug/incident.
version: 0.1.0
---

# Postmortem & Tech Debt Skill

Sink knowledge after the fact: (A) **blameless postmortems** after incidents/regressions so the same failure never repeats, and (B) a **tech debt registry** so debt is tracked, prioritized, and paid down deliberately instead of accruing silently. The closing loop of the SDLC — without it, bugs get fixed but lessons are lost.

> Uses Bug Hunting's root-cause methodology (what invariant broke?) and Change Impact Analysis (what was the blast radius) as inputs.

## Core Principle: Learn Systemically, Track Debt Deliberately

A bug fixed without a postmortem recurs. Debt accrued without a registry compounds until it blocks velocity. So: every significant incident gets a blameless retrospective, and every piece of debt gets a tracked entry with a repayment plan. **Blameless** means fix the system, not the person.

## Part A: Blameless Postmortem

### When to write one
- Production incident or rollback
- A bug that reached users (not caught pre-release)
- A regression that slipped past Regression Acceptance
- A "near miss" with real blast radius (caught by luck)

### Methodology
1. **Timeline** — factual, time-stamped sequence (detection → triage → mitigation → resolution). No interpretation yet.
2. **Impact** — user/business blast radius (who affected, how long, what data)
3. **Root cause** (5 Whys) — ask "why" until you hit a systemic cause, not a person
   - ❌ "dev made a typo" → ✅ "no type-check caught it / no test covered that path"
4. **Contributing factors** — what stacked up to allow it (missing test? monitoring gap? rushed review?)
5. **What went well** — detection fast? rollback worked? (reinforce what to keep)
6. **Action items** — specific, owned, dated, prevent recurrence
   - Each item: owner, due date, and which skill/stage would have caught it (feeds back into the SDLC)
7. **Lessons** — the one-sentence takeaways

### Blameless rules
- Describe **what** happened and **why** the system allowed it — never **who** did it
- "Human error" is never a root cause; it's a symptom of a system that let a human fail
- The test of a good action item: it changes the **system**, not the person

### Feedback into the SDLC
Each action item maps to a skill stage that should have caught it:
- "no test for this path" → Test Strategy / Implementation Guide
- "regression slipped" → Regression Acceptance / Change Impact
- "deployed without rollback" → Release Ops
- "design allowed the race" → Design & API Design
This closes the loop — postmortem findings strengthen the skills.

## Part B: Tech Debt Registry

### What counts as debt
- Code smells, duplication, overly complex modules
- Missing tests / low coverage in critical paths
- Workarounds / `TODO`/`FIXME`/`HACK` left in code
- Outdated dependencies / deprecated APIs
- Missing documentation / stale docs
- Architectural drift from intended design

### Entry format (per debt item)
- **ID** — unique handle
- **Location** — `file:line` or module
- **Type** — code / test / design / docs / dependency / architecture
- **Severity** — Blocks-velocity / Risky / Cosmetic
- **Interest** — what gets worse if unpaid (the cost of NOT fixing)
- **Principal** — effort to fix
- **Trigger to pay** — when does this become urgent? (touches this code? pre-release? scale threshold?)
- **Status** — open / planned / paid

### Prioritization (when to pay debt)
Pay debt when:
- You're already touching that code (lowest marginal cost)
- It's blocking a feature (high interest)
- It's in a critical path with rising risk (pre-release, scale growth)
Don't pay debt when:
- Cosmetic and untouched (low interest, low traffic)
- Rewriting would risk more than it solves (pay interest, document it)

### Anti-pattern
- ❌ "Refactor everything" sprints — debt isn't paid in bulk, it's paid opportunistically
- ❌ Tracking debt without severity → everything feels equally important → nothing gets paid
- ❌ Silent debt accrual (workarounds with no tracked entry) → compounds invisibly

## Output Format
\```
## Postmortem: <incident>
### Timeline: [time-stamped sequence]
### Impact: [blast radius]
### Root Cause (5 Whys): [systemic cause]
### Contributing Factors: [list]
### What Went Well: [list]
### Action Items: [owned, dated, maps-to-skill-stage]
### Lessons: [one-liners]

## Tech Debt Entry: <id>
### Location / Type / Severity / Interest / Principal / Trigger / Status
\```

## Resources

For postmortem templates, 5-Whys walkthrough, debt registry schema, and prioritization rubrics, consult **`references/postmortem-templates.md`**.
For scanning codebase for debt markers (TODO/FIXME/HACK/XXX), use **`scripts/scan-tech-debt.sh`**.
```

### ② 中文解读

**核心理念**：事后沉淀知识——(A) 事故/回归后**无指责复盘**让同类失败不再复发；(B) **技术债登记**让债务被跟踪、定优先级、刻意偿还而非静默累积。SDLC 收口闭环——没它，bug 修了但教训丢了。

**复用输入**：Bug Hunting 的根因方法论（什么不变量被破坏？）+ Change Impact Analysis（爆炸半径是什么）。

**核心原则：系统化学习，刻意跟踪债务**。不写复盘的 bug 会复发；无登记的债会复利直到阻塞开发速度。所以：每个重大事故写无指责复盘；每笔债有跟踪条目+偿还计划。**无指责 = 修系统不修人**。

**Part A 无指责复盘**：
- **何时写**：生产事故/回滚 / bug 到达用户（未在发布前抓到）/ 漏过 Regression Acceptance 的回归 / 有真实爆炸半径的"near miss"（靠运气抓到）
- **方法论**：
  1. **时间线**——事实、时间戳序列（检测→分诊→缓解→解决），先不解读
  2. **影响**——用户/业务爆炸半径（谁受影响、多久、什么数据）
  3. **根因**（5 Whys）——问"为什么"直到系统级原因，非个人（❌"开发打错字"→✅"无类型检查抓到/无测试覆盖那条路径"）
  4. **促成因素**——什么堆叠允许了它（缺测试？监控缺口？仓促 review？）
  5. **做对了什么**——检测快？回滚有效？（强化要保留的）
  6. **行动项**——具体、有人、有期、防复发；每条含 owner、due date、哪个技能/阶段本可拦（反哺 SDLC）
  7. **教训**——一句话要点
- **无指责规则**：描述**什么**发生及**为什么**系统允许了它——绝不**谁**做的；"人为错误"从不是根因——是让人类失败的系统症状；好行动项的检验：它改变**系统**而非人
- **反馈回 SDLC**：每行动项映射到本可拦的技能阶段——"无测试覆盖那条路径"→Test Strategy/Implementation Guide；"回归漏了"→Regression Acceptance/Change Impact；"无回滚部署"→Release Ops；"设计允许了竞态"→Design & API Design。这闭合循环——复盘发现强化技能

**Part B 技术债登记**：
- **什么算债**：代码坏味道/重复/过度复杂模块 / 缺测试/关键路径低覆盖 / workaround/TODO/FIXME/HACK / 过时依赖/弃用 API / 缺文档/过时文档 / 架构偏离意图设计
- **条目格式**：ID / 位置(file:line 或模块) / 类型(代码/测试/设计/文档/依赖/架构) / 严重度(阻塞开发速度/有风险/装饰性) / 利息(不还的代价) / 本金(还的工时) / 触发偿还时机(触碰这代码？发布前？规模阈值？) / 状态(open/planned/paid)
- **优先级**（何时还）：触碰这代码时（边际成本最低）/ 阻塞功能时（高利息）/ 关键路径风险上升时（发布前、规模增长）；别还：装饰性且未触碰（低利息低流量）/ 重写风险大于收益（付利息，记录它）
- **反模式**：❌"重构一切"sprint（债非批量还，是择机还）/ ❌无严重度跟踪（一切感觉同等重要→啥都没还）/ ❌静默债务累积（无跟踪条目的 workaround→不可见复利）

### ③ 使用示例

**触发**：用户说"这个事故写个复盘"或"盘点一下技术债"

**示例输出（复盘）**：
```
## Postmortem: 退款重复扣款事故 (SEV1)

### Timeline
- 14:02 用户报告重复扣款
- 14:05 on-call 确认
- 14:08 触发回滚(特性开关 off)
- 14:10 恢复, 无新重复扣款

### Impact: 23 用户受影响, 重复扣款 ¥4.6k 已退

### Root Cause (5 Whys)
1. 为何重复扣款? → 网关重试时无幂等
2. 为何无幂等? → 退款接口未实现幂等键
3. 为何没测出来? → 并发退款无测试
4. 为何无测试? → Regression 未覆盖并发场景
5. 为何未覆盖? → Change Impact 未追踪到并发调用方
→ 根因(系统级): 影响追踪不达传递调用方

### Action Items
- [ ] 加幂等键 — @张三 — 本周 — 本可被 Design/Implementation 拦
- [ ] trace-impact.sh 加传递调用方二跳 — @李四 — 本月

### Lessons: 幂等是金额类接口的硬要求; 影响分析要追传递调用方
```

**示例输出（技术债）**：
```
## Tech Debt Registry (scan-tech-debt.sh 扫出)

| ID | 位置 | 类型 | 严重度 | 利息 | 触发还 | 状态 |
| TD-001 | refund.go:120 | code | Risky | 并发无锁 | 触碰退款代码 | open |
| TD-002 | auth/* | test | Blocks | 无覆盖常坏 | 发布前 | planned |

### 优先级评分(利息×触近度×关键度)
- TD-001: 7分 → 现在还(正触碰+关键路径)
- TD-002: 8分 → 排进下迭代
```

**脚本**：`bash scripts/scan-tech-debt.sh src/` 扫 TODO/FIXME/HACK 生成债登记草稿。

---

## 附：使用说明

### 本文与技能目录的关系
- **本文** = 19 个 SKILL.md 正文合并 + 中文解读 + 使用示例（人读，理解每个技能执行什么）
- **`~/.claude/skills/<name>/SKILL.md`** = Claude 实际加载执行的文件（机器读，用英文原版）
- **`references/*.md`** = Tier 3 深度资料（按需 Read）
- **`scripts/*.sh`** = 自动化（执行取输出，不进上下文）

### 双语格式说明
每个技能三部分：
1. **① SKILL.md 正文（英文原版，可直接加载）**——保留英文，可直接复制到 `~/.claude/skills/<name>/SKILL.md`（英文 description 保证语义触发准确）
2. **② 中文解读（便于理解）**——把英文 body 的方法论、模式、门禁翻译成中文，结构对应
3. **③ 使用示例**——中文，展示触发方式 + 执行流程 + 具体输出

### 如何把正文装回去
若要安装，复制整个技能目录（含 references/scripts）到 `~/.claude/skills/`：
```bash
cp -r skillforge/skills/* ~/.claude/skills/
```
本文英文原版部分可直接复制到对应 `<name>/SKILL.md`（注意保留 frontmatter 的 `---` 分隔）。

### 触发方式
| 方式 | 例子 |
|------|------|
| 自然语言 | "帮我彻底修这个 bug" → Bug Resolution |
| 斜杠命令 | `/bug-hunting` |
| 组合内部引用 | "上线前检查" → Pre-Merge 自动调 Code Review+Edge+Security |

### 关键术语对照表

| 英文 | 中文 |
|------|------|
| Adversarial Verification | 对抗式验证 |
| Blast Radius | 爆炸半径 |
| Confidence Score | 置信度评分 |
| Contract-First | 契约优先 |
| ADR (Architecture Decision Record) | 架构决策记录 |
| TDD Red-Green-Refactor | TDD 红绿重构 |
| Conventional Commits | 约定式提交 |
| Golden Signals | 黄金信号（延迟/流量/错误/饱和） |
| Canary Release | 金丝雀（灰度）发布 |
| Rollback Plan | 回滚预案 |
| Blameless Postmortem | 无指责复盘 |
| 5 Whys | 5 问法（追根因） |
| Tech Debt Registry | 技术债登记表 |
| Idempotency | 幂等性 |
| Expand-then-Contract | 扩展-后收缩（零停机迁移） |
| Consumer-Driven Contracts | 消费方驱动契约 |
| Hold Gate | 阶段间保留门禁 |
| SHIP / HOLD | 发布 / 保留（不发） |
| ACCEPTED / REJECTED | 接受 / 拒绝 |
| Must-run / Must-update (test set) | 必须跑 / 必须更新（测试集） |
| Obsolete Assertion | 过时断言（测试断言了旧行为） |
| Real Regression | 真回归 |
| YAGNI | You Aren't Gonna Need It（别过度实现） |
| DRY | Don't Repeat Yourself（别重复） |
| INVEST | 故事质量标准（独立/可协商/有价值/可估/小/可测） |
| DoD (Definition of Done) | 完成定义 |
