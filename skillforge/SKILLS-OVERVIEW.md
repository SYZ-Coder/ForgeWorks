# SkillForge 技能完整说明

> 面向 AI 编程的可复用技能库，覆盖**需求 → 设计 → 开发 → 代码审核 → 测试（单元/验收/集成/边界） → bug追踪修复 → 安全审查 → 变更影响分析 → 合并/发布** 完整生命周期。
>
> 技能内容跨平台通用（Claude Code / Cursor / Codex），每个技能 = 方法论 + 模式库 + 检查清单。
>
> - **7 个原子测试/质量技能**（#1–#7）
> - **6 个生命周期扩展技能**（#8–#13：需求 / 设计 / 实现 / 回归 / 发布运维 / 变更影响）——补齐"开发前段"与"上线后段"
> - **6 个组合流水线/沉淀技能**（pre-merge / bug-resolution / test-pipeline / feature-release / sdlc-orchestrator / postmortem-tech-debt，见各自 SKILL.md）

---

## 技能全景图

| # | 技能 | 覆盖环节 | 核心价值 |
|---|------|---------|---------|
| 1 | **Code Review Checklist** | 代码审核 | 高信号审查，过滤假阳性 |
| 2 | **Test Strategy** | 单元测试 | 先规划再写，覆盖无缺口 |
| 3 | **Acceptance Testing** | 功能测试 | 业务驱动，验收标准 |
| 4 | **Integration Testing** | 集成测试 | 契约/mock/环境/多服务 |
| 5 | **Edge Case Hunting** | 边界检查 | 猎杀隐藏异常场景 |
| 6 | **Bug Hunting** | bug追踪修复 | 根因分析，防复发 |
| 7 | **Security Patterns** | 安全审查 | 9模式+25漏洞类 |
| 8 | **Requirement Analysis** | 需求分析 | 验收标准前置，消除"做错需求" |
| 9 | **Design & API Design** | 设计/接口设计 | 契约优先，ADR，对抗式设计评审 |
| 10 | **Implementation Guide** | 开发实现 | TDD红绿循环，契约驱动，小步提交 |
| 11 | **Regression Acceptance** | 回归验收 | 验证改动未破坏既有行为 |
| 12 | **Release Ops** | 发布运维 | 灰度/回滚/监控/发布后健康验证 |
| 13 | **Change Impact Analysis** | 变更影响分析 | 爆炸半径追踪，回归联动 |

---

## 1. Code Review Checklist（代码审核）

### 功能
用 5 个经验证的审查模式做高信号代码审查，置信度 ≥80 才报。

### 5 个质量模式
1. **对抗式验证**：派多个"怀疑者"试图推翻每个发现，多数推翻就否决——过滤假阳性
2. **多样视角**：正确性/安全/性能/可复现 4 个不同镜头
3. **评委团**：多个独立方案评分后合成——适合架构决策
4. **Loop-until-dry**：持续审查直到连续 K 轮无新发现
5. **完整性批评**：最后一道"还漏了什么"

### 5 个审查维度
正确性 / 安全 / 质量 / 规范 / 测试

### 适用场景
- PR review（同事提交，深度审查）
- 提交前自审
- 架构方案选型对比
- 关键业务改动审查（支付/认证）
- 定期代码质量巡检

### 不适用 / 边界
- 静态类型/lint 能查的问题（用工具，别靠 AI）
- 团队特定规范（需配合项目 CLAUDE.md）

### 触发短语
"review my code"、"check this PR"、"find issues"、"audit this code"

---

## 2. Test Strategy（测试策略）

### 功能
在写测试前先设计测试策略，确保覆盖全面，避免"想到哪测到哪"。

### 核心方法论
1. **目标分析**：公开接口、分类（纯函数/有状态/异步/IO）、输入域映射
2. **类别选择**：单元/集成/属性/边界/错误路径
3. **优先级**：P0 关键路径 / P1 常见场景 / P2 边界错误 / P3 防御
4. **覆盖率目标**：行≥80%、分支≥70%，不追 100%

### 4 种覆盖率提升策略
1. Gap-fill（已有测试、低覆盖）
2. Priority-driven（新模块）
3. Error-path-first（关键系统）
4. Dependency-driven（大型代码库）

### 适用场景
- 新模块/新功能设计测试方案
- 补覆盖率（不知道从哪补）
- TDD 开发
- 重构前补测试保护

### 不适用 / 边界
- 集成测试（用 Integration Testing 技能）
- 功能/验收测试（用 Acceptance Testing 技能）
- 边界case发现（用 Edge Case Hunting 技能）

### 触发短语
"write tests"、"add coverage"、"how to test this"、"test strategy"

---

## 3. Acceptance Testing（功能/验收测试）

### 功能
验证软件是否满足**业务需求**——做的是客户需要的事，而非代码层面的"能跑通"。

### 核心原则：业务驱动
- 用业务语言写，不是代码黑话
- 映射到用户故事 / 需求
- 回答："这满足业务需求吗？"
- 作为活规范（测试通过 = 需求满足）

### BDD / Gherkin 模式
```gherkin
Feature: 支付退款
  Scenario: 30天内全额退款
    Given 20天前的订单已全额支付
    When 客户申请全额退款
    Then 退款金额等于订单总额
    And 订单状态变为"已退款"
```

### 方法论
1. 提取验收标准（Given/When/Then）
2. 定义用户故事（As a... I want... So that...）
3. 选格式（BDD / Spec-by-Example / Checklist / Example Mapping）
4. 映射端到端业务流程（下单→支付→发货→退款）

### 适用场景
- 验证功能是否满足业务需求
- BDD/验收测试开发
- 与产品/业务方对齐验收标准
- 用户故事拆解测试

### 不适用 / 边界
- 单元测试（用 Test Strategy）
- 性能/安全测试

### 触发短语
"acceptance tests"、"business requirements"、"BDD"、"Gherkin"、"user story testing"

---

## 4. Integration Testing（集成测试）

### 功能
多组件交互的集成测试方法论——这是 Test Strategy 之外最易缺失的环节。

### 依赖策略决策（核心）
| 依赖类型 | 推荐策略 | 原因 |
|---------|---------|------|
| 自有数据库 | Real（testcontainers） | 抓 mock 抓不到的 schema/事务 bug |
| 自有内部服务 | Real 或 契约测试 | 验证真实交互 |
| 外部第三方 API | Mock / 录制回放 | 不可控，需确定性 |
| 消息队列 | Real（testcontainers） | 测生产者/消费者接线 |
| 时间/时钟 | 注入（mock clock） | 时间相关测试可复现 |

### 契约测试（Consumer-Driven Contract）
解决"服务 B 改 API → B 测试通过 → A 生产崩"：
- 消费者记录期望 → contract.json（Pact）
- 提供者在 CI 验证契约 → 破坏性变更部署前就失败

### 适用场景
- 测试服务间交互
- API 契约/兼容性验证
- 测试环境搭建（testcontainers/compose）
- 多服务数据流验证
- mock/stub 策略决策

### 不适用 / 边界
- 单元测试（用 Test Strategy）
- 单纯的 UI/验收（用 Acceptance Testing）

### 最大坑（#1 杀手）
**过度 mock** → 测试通过但生产崩。优先用真实依赖。

### 触发短语
"integration tests"、"contract testing"、"mock strategy"、"testcontainers"、"multi-service test"

---

## 5. Edge Case Hunting（边界/异常猎杀）

### 功能
系统性找出测试和代码遗漏的边界、异常、隐藏场景——上线后出 bug 的最大来源。

### 5 大类边界
1. **数值边界**：0/空/null、最大最小、负数、溢出、off-by-one、Unicode、超大输入
2. **状态转换**：转换前后、并发修改、中断部分状态、循环依赖、重入
3. **环境条件**：时序/超时/竞态、规模、时区/编码、网络（分区/延迟/丢包/重复）、资源耗尽
4. **隐藏假设**（最隐蔽）：假设输入格式、假设外部服务总返回、假设顺序、假设单线程
5. **横切关注**：安全、性能、兼容性边界

### 完整 checklist
数值 / 字符串 / 日期时间 / 并发 / 文件IO / 网络 / 状态 / 安全 各类勾选项

### 适用场景
- 测试写完后查漏补缺
- 上线前最后一道检查
- 涉及金钱/并发/外部依赖的敏感逻辑
- 压测前场景梳理

### 不适用 / 边界
- 设计测试策略（用 Test Strategy）
- 已知的常规测试（这个专找"没想到的"）

### 触发短语
"find edge cases"、"boundary conditions"、"what could go wrong"、"missing test scenarios"

---

## 6. Bug Hunting（bug 追踪修复）

### 功能
系统化 bug 定位与修复方法论 + 30+ 常见 bug 模式库，根治"只修症状不修根因"。

### 五步法
1. **Reproduce**：精确错误 + 复现条件 + 确认可复现
2. **Trace**：从错误点反向追踪调用链、数据流、所有触发路径
3. **Root cause**：什么不变量被破坏？置信度 0-100。找**所有**边界
4. **Fix the root cause**：非症状，最小且精准
5. **Verify**：跑测试、查回归、确认所有触发已处理

### 10 大 bug 模式（30+ 子项）
空指针 / 竞态并发 / 内存资源 / 逻辑错误 / 错误处理失败 / 输入校验 / 状态管理 / API集成 / 浮点数值 / 资源泄漏

### 置信度评分
0 推测 | 50 可能未验证 | 80 强证据 | 100 可演示复现
**只有 ≥80 才动手修。**

### 6 语言调试策略
JS/TS、Python、Java/Kotlin、Rust、Go、C/C++ 各自的工具和常见坑

### 适用场景
- 运行时错误（空指针、越界、KeyError）
- 偶发性 bug（高并发下偶尔失败）
- 竞态/并发问题
- 内存/资源泄漏
- 逻辑错误（计算/分页/金额错乱）
- **修复后又复发**（说明一直在修症状）

### 不适用 / 边界
- 生产日志分析/监控（代码层定位够，生产可观测性另需补充）
- 纯架构问题

### 触发短语
"fix a bug"、"debug an error"、"trace a crash"、"find root cause"、"null pointer"、"race condition"

---

## 7. Security Patterns（安全审查）

### 功能
9 类快速模式检查 + 25+ OWASP 漏洞类别的安全审查。

### 9 类快速模式预筛
1. 命令注入（`os.system`、`subprocess(shell=True)`）
2. XSS（`innerHTML`、`dangerouslySetInnerHTML`）
3. eval/Function 危险用法
4. 不安全反序列化（`pickle.loads`、`yaml.load`）
5. SQL 注入（字符串拼接、f-string）
6. 硬编码密钥
7. 路径穿越
8. 弱加密（MD5/SHA1 用于密码）
9. 禁用 TLS

### 25+ OWASP 漏洞类
注入 / XSS/CSRF/SSRF / 认证授权 / 数据泄露 / 加密失败 / 反序列化 / 配置 / 依赖漏洞 / DoS 资源耗尽

### 危险命令黑名单
`rm -rf /`、`mkfs`、`dd to /dev/sd*`、fork bomb、`chmod -R 777 /`、`curl|sh`

### 严重度分级
Critical（RCE/数据泄露）/ High（提权）/ Medium（信息泄露）/ Low（加固）

### 适用场景
- 处理用户输入（表单/URL/参数进数据库/命令）
- 认证/授权逻辑（登录/JWT/session）
- 文件操作（上传/下载/路径拼接）
- 外部数据反序列化
- 密钥管理
- 上线前安全审计

### 不适用 / 边界
- 渗透测试（这个是代码层审查，非黑盒）
- 合规审计（需专门工具）

### 触发短语
"check security"、"find vulnerabilities"、"injection"、"XSS"、"is this code secure"

---

## 8. Requirement Analysis（需求分析）

### 功能
在设计与编码**之前**拆解需求，找出歧义、前置验收标准、评估影响范围——根治"做错了需求"。是整个 SDLC 的最前端，输出直接喂给 Acceptance Testing 和 Design。

### 核心原则：先澄清再做
- 用自己的话复述需求（复述不清 = 需求模糊）
- 主动找**没说**的：边界、隐含假设、非功能需求、范围外
- 验收标准**前置**（Given/When/Then），不是写完代码才想
- 默认：**需求上绝不猜**——记成待澄清问题

### 方法论
1. 复述需求确认理解
2. INVEST 拆解故事（独立/可协商/有价值/可估/小/可测）
3. 歧义猎杀 → 澄清问题清单
4. 验收标准前置（Given/When/Then，覆盖成功+失败路径）
5. 影响范围评估（动了哪些模块/依赖/下游）
6. 完成定义（DoD 清单）

### 适用场景
- 接到新需求、功能立项
- 需求模糊或有歧义
- 与产品/业务对齐验收标准
- 评估改动影响面

### 不适用 / 边界
- 这里不设计"怎么做"（用 Design & API Design）
- 不写实现（用后续开发技能）

### 触发短语
"analyze this requirement"、"break down the requirement"、"clarify requirements"、"acceptance criteria upfront"、"INVEST"、"definition of done"

---

## 9. Design & API Design（设计 / 接口设计）

### 功能
编码前设计解决方案：契约优先的 API 设计、数据模型、ADR 架构决策记录，并用对抗式评审审设计。位于需求分析（做什么）和实现（怎么写）之间。

### 核心原则：契约优先，决策留痕
- 先定接口契约（消费方可立即对着开发）
- 每个非平凡决策写 ADR（背景/选项/决定/后果）
- **对设计做对抗式评审**（复用 Code Review Checklist 的多视角/对抗式验证），设计阶段改比实现后改便宜 10×

### 方法论
1. 复述问题（承接 Requirement Analysis 的验收标准）
2. 契约优先 API 设计（端点/请求响应/错误目录/幂等/版本）
3. 数据模型设计（实体/索引/约束/迁移可回滚）
4. ADR 记录决策
5. 对抗式设计评审（正确性/失败/规模/变更/安全/可观测 6 镜头）

### 设计反模式（出现即驳回）
- 无错误契约 / 破坏性变更无迁移路径 / 紧耦合 / 契约藏副作用 / 无 ADR 的真决策

### 适用场景
- 新功能技术方案设计
- API / 数据模型设计
- 架构决策选型对比
- 接口契约评审

### 不适用 / 边界
- 只定义契约，不写实现细节
- 破坏性变更必须有迁移方案（强制）

### 触发短语
"design the solution"、"API design"、"data model"、"architecture decision"、"ADR"、"contract-first"、"OpenAPI"、"review this design"

---

## 10. Implementation Guide（开发实现）

### 功能
桥接设计与审查：用 TDD 红绿重构循环、按契约实现、小步提交，让代码到 review 时已有测试且符合契约——根治"先实现后补测试"。位于 Design & API Design（怎么做）和 Code Review Checklist 之间。

### 核心原则：小步、每步验证
- 写一个失败的测试 → 让它过 → 重构，循环往复
- 每步小到几秒可验证，设计契约是恒定参照
- 实现**到**契约：不擅自增删字段，不静默偏离设计

### 方法论
0. 承接（契约 + 验收标准 + 影响范围齐全才动手）
1. TDD 红绿重构循环（红=写一个失败测试，绿=最小实现，重构=不改行为优化结构）
2. 契约驱动实现（错误目录每条 → 实现 + 测试）
3. 小步提交（Conventional Commits，一逻辑变更一提交，可单独 revert）
4. worktree 隔离并发改动
5. 对齐项目规范（CLAUDE.md / lint / 既有风格）
6. 评审前自检（验收全过、lint/type 干净、must-run 测试集绿）

### 反模式（出现即拒）
- 先实现后补测试 / 大块实现 / 越界实现（YAGNI）/ 测试耦合私有内部 / 静默偏离契约

### 适用场景
- 按设计实现新功能
- TDD 开发循环
- 重构（保持测试绿的循环）

### 不适用 / 边界
- 不设计（用 Design & API Design）
- 实现中发现契约错 → 回 Design 改 ADR，不静默偏离

### 触发短语
"implement this feature"、"write the code"、"TDD"、"red green refactor"、"code this up"、"follow the design"、"implement the API contract"

---

## 11. Regression Acceptance（回归验收）

### 功能
改动（bug修复或功能修改）**之后**的闭环验证：确认改动有效、没破坏别的、验收标准仍成立。区别于首次 Acceptance Testing（验证新行为）——这个验证**既有行为在改动后存活**。根治"修好了但崩了三处"。

### 核心原则：改动不得退化已工作的行为
- 三轴同时验证：改动本身有效 + 爆炸半径无破坏 + 验收标准仍成立
- 修复引入回归 ≠ 修复，只是把 bug 搬了个位置

### 方法论
1. 承接（改动 + 验收标准 + 来自 Change Impact 的 must-run/must-update 集）
2. 验证改动本身（复现 case 过、契约匹配、边界都处理）
3. 跑 must-run 回归集（changed-code 测试全绿）
4. 区分 must-update 测试失败：断言旧行为（更新测试）还是真回归（改动错）
5. 冒烟关键路径（含出 bug 的路径 + 核心业务流）
6. 复检验收标准（之前过的场景仍过）
7. 决策：ACCEPTED 合并 / REJECTED 回退

### 核心区分（关键技能）
测试在改动后失败时：
- 断言了**旧**（被有意改掉的）行为 → 更新测试
- 断言了**不应变**的行为 → 真回归 → 拒绝改动
- 不确定 → 默认当真回归调查（安全优先）

### 适用场景
- bug 修完验证
- 功能改动后回归确认
- 合并/发布前的最终证据

### 不适用 / 边界
- 不替代测试执行，只做"该跑哪些+怎么判"
- 无 Change Impact 时 must-run 集是猜的 → 先做影响分析

### 触发短语
"verify the fix"、"regression test"、"did this break anything"、"confirm no regression"、"re-accept after change"、"smoke test after change"、"post-fix verification"

---

## 12. Release Ops（发布运维）

### 功能
发布的运维半程：从"代码通过 Feature Release"到"上线生产并验证健康"。Feature Release 答"能不能发"，这个答"怎么安全地发 + 发完怎么知道健康"。根治"部署即祈祷"。

### 核心原则：安全发布、验证存活、预设备份回滚
- 分阶段发布（非 big-bang）
- 发布后健康验证（golden signals）
- 回滚预案**部署前就定好**（事故中没法冷静思考）
- 没有干净回滚路径 → 不发，或用特性开关

### 方法论
1. 发布前就绪（Feature Release=SHIP + Regression=ACCEPTED + Impact 风险）
2. 回滚预案（方法 + 触发阈值 + 负责人，部署前填好并测试）
3. 分阶段发布策略（特性开关 / canary / 分层 / 蓝绿；定义阶段间 hold gate）
4. 监控告警（golden signals 仪表 + 回滚阈值告警 + on-call）
5. 部署（按策略执行，阶段间查 gate）
6. 发布后健康验证（延迟/流量/错误/饱和 + 业务 KPI + 冒烟关键路径）
7. 回滚决策（超阈值即回滚，先回滚后调查）
8. 沟通与记录（通知消费方 + changelog + 必要时复盘）

### 适用场景
- 生产发布 / 灰度上线
- 制定回滚预案
- 发布后健康监控
- go-live 运维操作

### 不适用 / 边界
- 不替代 Feature Release 的质量门禁（它消费 SHIP 决策）
- 不可逆变更（破坏性迁移）需额外人工签批

### 触发短语
"deploy this"、"release to production"、"rollout"、"canary"、"rollback plan"、"post-deploy verification"、"go-live"、"ship to prod"

---

## 13. Change Impact Analysis（变更影响分析）

### 功能
评估一次改动的**爆炸半径**：哪些调用方/依赖/测试/数据/配置/文档受影响，回归风险多大。全 SDLC 复用——喂给 Pre-Merge、Test Pipeline、回归验收、Release Ops。根治"改一个函数三个服务崩了"。

### 核心原则：改动是图，不是 diff
- diff 只显示改了哪几行；影响沿**依赖图**传播
- 行为修改（签名不变、结果变了）= **最危险**，编译器抓不到
- 区分"测试现在失败是回归"还是"测试断言了旧行为该更新"

### 方法论
1. 定义改动面（符号 + 改动类型 + 基线风险）
2. 追踪依赖图（直接调用方/传递调用方/数据消费方/契约消费方/外部消费方）
3. 测试影响（必须跑的 + 必须更新的）
4. 数据/配置影响（迁移/回滚/特性开关）
5. 文档/契约影响（API 文档/changelog/通知消费方）
6. 风险评分 0-100 + 门禁建议

### 改动类型基线风险
| 类型 | 基线风险 |
|------|---------|
| 新增（非破坏） | 低 |
| 签名扩展（兼容） | 低-中 |
| 签名修改（破坏） | 高 |
| **行为修改（静默）** | **最高** |
| 删除（破坏） | 高 |

### 适用场景
- 改动前评估影响 / 回归风险
- 合并前决定跑哪些测试
- 破坏性变更评估
- 发布回归范围界定

### 不适用 / 边界
- 只分析影响，不替代测试执行
- 外部/未知消费方需人工确认

### 触发短语
"what will this change affect"、"impact analysis"、"regression risk"、"blast radius"、"what depends on this"、"breaking change risk"

---

## 14. SDLC Orchestrator（全流程编排）

### 功能
**主编排器**：一次触发把功能从原始需求一路走到生产发布。所有流水线的超集——起点是 Requirement Analysis，终点是 Release Ops。一个触发，一个 SHIP-TO-PROD 答案，无需人工跳阶段。

### 编排的技能（不修改它们）
Requirement Analysis → Design & API Design → Implementation Guide → Pre-Merge Quality → Test Pipeline → Bug Resolution（如需）→ Regression Acceptance → Release Ops。Change Impact Analysis 作为横切暗流在每个动代码的阶段提供 must-run 集/爆炸半径/风险分。

### 为什么组合
功能只有走完**整条链**才算真正上线：对的需求→对的设计→对的实现→干净审核→全测试→无回归→安全发布。每阶段门禁下一段，上下文（验收标准/契约/影响范围）前传不重推导。一次 go/no-go 答案，而非八份互不相连的报告。

### 门禁流转
- S1 需求：澄清完、验收标准写好
- S2 设计：APPROVED、契约满足所有验收标准
- S3 实现：TDD、每个验收标准有过测、lint 干净
- S4 Pre-Merge：无 Critical、无 High 安全
- S5 测试：覆盖率达标、验收过、集成绿、边界覆盖
- S5b Bug Resolution：缺陷闭环（上限3次）
- S6 回归：ACCEPTED、无回归
- S7 发布：RELEASED、golden signals 稳、KPI 在轨
任一门禁失败 → HOLD，报阻塞阶段 + 原因

### 适用场景
- "把这个功能从需求做到上线"
- 新功能端到端交付
- spec → prod 一条龙

### 不适用 / 边界
- 点任务用具体技能更快（如只 pre-merge 用 Pre-Merge Quality）
- 小改动部分阶段可 N/A，但必须一句话说明理由

### 触发短语
"take this from requirement to production"、"full lifecycle"、"end to end"、"ship this feature completely"、"from spec to prod"、"run the whole pipeline"

---

## 15. Postmortem & Tech Debt（复盘与技术债）

### 功能
事后沉淀知识：(A) 事故后**无指责复盘**让同类失败不再复发；(B) **技术债登记**让债务被跟踪、定优先级、刻意偿还而非静默累积。SDLC 的收口闭环——没有它，bug 修了但教训丢了。

### 核心原则：系统化学习，刻意跟踪债务
- 每个重大事故写无指责复盘
- 每笔债务有登记条目 + 偿还计划
- **无指责** = 修系统，不修人；"人为错误"是症状不是根因

### Part A 无指责复盘方法论
1. 时间线（事实，时间戳，无解读）
2. 影响（用户/业务爆炸半径）
3. 根因（5 Whys，追到系统级而非个人）
4. 促成因素 / 做对了什么 / 行动项（有人、有期、映射到哪个技能阶段本可拦住）
5. 教训一句话

### Part B 技术债登记
每笔债：ID / 位置 / 类型(代码/测试/设计/文档/依赖/架构) / 严重度 / 利息(不还的代价) / 本金(还的工时) / 触发偿还时机 / 状态

### 偿还优先级（评分=利息×触近度×关键度）
- ≥7 现在还（高利息+正被触碰+关键路径）
- 4-6 排进下次触碰该区域的迭代
- ≤3 记录，择机还

### 反馈回 SDLC
每条行动项/债务映射到一个技能阶段（"没测覆盖"→Test Strategy；"回归漏了"→Change Impact/Regression；"没回滚"→Release Ops）。让登记表成为**技能改进的待办**，闭合从"事故"到"更强技能"的环。

### 适用场景
- 生产事故/回滚后复盘
- bug 到达用户后复盘
- 累积的技术债盘点与排期
- 决定"该不该现在重构这个"

### 不适用 / 边界
- 不替代 Bug Hunting 的代码层根因定位（复用其方法论）
- 债务严重度需人工评估（脚本只扫标记）

### 触发短语
"write a postmortem"、"incident retrospective"、"5 whys"、"track tech debt"、"log technical debt"、"prioritize tech debt"、"code smell inventory"、"should we refactor this"

---

## 按工作流选用

```
需求 ──→ 设计 ──→ 开发 ──→ 代码审核 ──→ 测试 ──→ bug修复 ──→ 回归验收 ──→ 合并/上线
 │         │                 │            │          │           │            │
 #8         #9          #1 Code Review   #2-5       #6          #10          #组合流水线
Requirement  Design &     Test Pipeline   Bug       Change       Pre-Merge /
 Analysis    API Design   Edge Hunt      Hunting   Impact        Feature Release
                                                              Analysis
 ↑                                                              ↑
 └──── 验收标准前置（喂给所有验收环节）─────────────────────────┘
         └──── 变更影响分析（review/测试/回归/发布 共享）────┘
```

## 一句话决策

| 你正在做什么 | 用这个 |
|-------------|--------|
| 拆解需求 / 澄清模糊 / 验收标准前置 | Requirement Analysis |
| 设计接口 / 数据模型 / 技术方案评审 | Design & API Design |
| 实现新功能 / TDD 开发循环 | Implementation Guide |
| 评估改动影响范围 / 回归风险 | Change Impact Analysis |
| review 代码 | Code Review Checklist |
| 写单元测试/补覆盖率 | Test Strategy |
| 验证业务需求/写功能测试 | Acceptance Testing |
| 测服务间交互 | Integration Testing |
| 找漏测的边界 | Edge Case Hunting |
| 修 bug（尤其偶发/复发的） | Bug Hunting |
| 涉及用户输入/认证/金钱/外部数据 | Security Patterns |
| 验证改动未破坏既有行为 / 修完回归确认 | Regression Acceptance |
| 合并前质量门禁 | Pre-Merge Quality Pipeline |
| bug 彻底闭环修复 | Bug Resolution Pipeline |
| 完整测试流水线 | Test Pipeline |
| 功能发布 go-live 清单 | Feature Release Pipeline |
| 生产发布 / 灰度 / 回滚 / 发布后验证 | Release Ops |
| 从需求一路做到上线（端到端） | SDLC Orchestrator |
| 事故复盘 / 5 Whys / 技术债登记排期 | Postmortem & Tech Debt |

## 跨平台使用

| 工具 | 文件位置 | 触发 |
|------|---------|------|
| **Claude Code** | `.claude/skills/<name>/SKILL.md` | 自动语义匹配 |
| **Cursor** | `.cursor/rules/<name>.mdc` | globs 文件匹配 |
| **Codex** | `AGENTS.md` | 总是加载 |

适配文件已生成在 `skillforge/cross-platform/`。

---

*技能库覆盖 AI 编程完整生命周期（需求→设计→审核→测试→bug修复→回归→上线），每个都是可执行方法论，非泛泛而谈。*
