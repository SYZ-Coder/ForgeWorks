# LoopEngine 使用指南

> 覆盖完整研发闭环的 loop 编排引擎：[范围分析 → 多视角审查 → 修复 → 测试数据准备 → 测试 → 置信度评估 → 质量门禁]。
>
> 团队查阅用。能力清单 + 配置 + 场景 + 验收，一份齐全。
>
> 相关文档：
> - [OVERVIEW.md](OVERVIEW.md) — 一页纸总览（功能/使用/场景/原理/借鉴能力）
> - [README.md](README.md) — 项目总览（定位/快速开始/产物/复用）
> - [AGENTS-GUIDE.md](AGENTS-GUIDE.md) — 6 个 agent 详解（职责/机制/配置/扩展）

---

## 目录

- [一、定位](#一定位)
- [二、功能全景](#二功能全景)
- [运行机制（多 Agent 执行原理）](#运行机制多-agent-执行原理)
- [三、快速开始](#三快速开始)
- [四、配置详解](#四配置详解)
- [五、典型场景](#五典型场景)
- [六、输出产物](#六输出产物)
- [七、升级与断点续跑](#七升级与断点续跑)
- [八、验收状态](#八验收状态)
- [九、排错 FAQ](#九排错-faq)

---

## 一、定位

把研发质量做成**自动收敛的循环**：以质量门禁为终点，循环驱动审查/修复/测试，直到收敛、升级人工、或达上限。

- **多 agent**：每个阶段独立 agent，各配模型
- **平台级**：可接入任何项目（yaml 配置）
- **独立项目**：内置 loop 引擎（`qa_loop.py` + `fallback_chain.py`），零 skillforge 依赖，设计借鉴 Claude Code/skillforge 模式

---

## 二、功能全景

### 6 阶段流水线

```
[0 Scope] → [1 Review] → [2 Fix] → [3 TestData] → [4 Test] → [5 Confidence] → [6 Gate]
                                                                      │
                              pass ← ────────────────────────────────┤
                              continue → 回 [2 Fix]（去重防抖）
                              escalate  → AskUserQuestion（不静默失败）
```

| 阶段 | Agent | 产出 |
|------|-------|------|
| `[0 Scope]` | scope-analyzer | 修改范围清单 + 修改方案草案（仅首轮） |
| `[1 Review]` | code-reviewer | 多视角 Finding[]（correctness/security/quality/tests） |
| `[2 Fix]` | bug-fixer | 修复 + solution（写回 Finding） |
| `[3 TestData]` | test-data-preparer | 测试数据来源报告（4 类源） |
| `[4 Test]` | test-runner | TestStatus（pass/fail + 覆盖率） |
| `[5 Confidence]` | confidence-evaluator | 每条修复置信度(0-1) + 证据 + checklist |
| `[6 Gate]` | QualityGates | pass / continue / escalate |

### 4 类测试数据来源（`[3 TestData]` 统一管理）

| 数据源 | 策略 | 适用 |
|--------|------|------|
| `unit_fixture` | synthetic | 单元测试边界值 |
| `db_seed` | anonymize | 集成测试 DB 种子（脱敏） |
| `api_cassette` | replay | 外部 API 录制回放 |
| `mq_message` | real | Kafka 真 broker（group 隔离 + 异步断言） |

### 5 种数据来源策略

| 策略 | 含义 |
|------|------|
| `synthetic` | 合成（按 schema/边界值） |
| `fixture` | 固定黄金样本 |
| `sample` | 采样真实数据 |
| `anonymize` | 真实数据脱敏 |
| `replay` | 录制回放 |

### 12 项核心机制

| 机制 | 作用 |
|------|------|
| 多 agent loop 编排 | 6 阶段串联，去重防抖 |
| **多视角并行 Review** | correctness/security/quality/tests 4 视角并行（真实运行 `--no-dry-run`） |
| FallbackChain 模型层 | 每 agent 独立模型，中转代理/直连，错误分类重试 |
| **checkpoint 断点续跑** | 每轮 JSON 落盘，`--resume` 跨轮续跑 |
| **跨会话 Memory** | `.qa-memory.json` 记已修 findings 签名，重跑不重复报（借鉴 Claude Code Memory） |
| 升级路径（3 种） | 连续新Critical / 不收敛 / 达上限 → AskUserQuestion |
| 收敛检测 | open 是否在降 |
| 置信度门禁 | fixed 修复须达阈值（默认关） |
| 去重 | 本轮已知 + 跨会话已修 都不重复报告 |
| 结构化通信 | agent 间传 JSON（解析写回数据结构），不传文本 |
| 真实执行 | test-runner 用 Bash 真跑测试，不编造结果 |
| 数据生命周期 | per-test 隔离 + 用后清理（DB 种子/MQ purge） |

---

## 运行机制（多 Agent 执行原理）

理解引擎怎么跑——这一节讲清楚**执行模型、并行、数据流、收敛、容错**。

### 1. 两种执行模式

| 模式 | 触发 | 行为 | 何时用 |
|------|------|------|--------|
| **dry_run**（默认） | `python run.py` | 顺序 mock，不调模型、不并行。验证编排/收敛/升级逻辑 | 演示、验证配置、CI smoke |
| **真实运行** | `--no-dry-run` | **真·多 agent**：读 `.md` 系统提示 + 调各自模型 + 结构化通信 + Review 并行 | 实际质量门、PR 检查 |

dry_run 与真实运行走**同一套编排逻辑**，差别只在 agent 调用层（mock vs 真实 LLM）——所以 dry_run 验证的流程逻辑对真实运行也成立。

### 2. 单轮执行流程（6 阶段时序）

```
每轮(iteration):
  [0 Scope]      首轮: scope-analyzer → scope_report + change_plan
  [1 Review]     真实时: correctness/security/quality/tests 4 视角【并行】→ 合并去重 Finding[]
  [2 Fix]        bug-fixer 逐条 open Finding → 修复 + 写回 solution/status
  [3 TestData]   test-data-preparer → TestDataReport(4 类数据源)
  [4 Test]       test-runner 真实执行测试命令 → TestStatus(pass/fail/覆盖率)
  [5 Confidence] confidence-evaluator → 每条 fixed Finding 打置信度+证据+checklist
  [6 Gate]       QualityGates 评估:
                   pass    → 收敛, 结束
                   continue→ 回 [2](去重已修项, 防抖)
                   escalate→ AskUserQuestion(不静默失败)
```

### 3. 并发模型（多视角并行）

**只有真实运行才有真并行**，并行点在 Review 阶段：

- correctness / security / quality / tests **4 个视角同时跑**（`ThreadPoolExecutor`）
- 每个视角 = 一次独立的 `code-reviewer` agent 调用（共享 system_prompt，prompt 焦点不同）
- 合并时按 `file:issue` 去重
- 实测：4 视角各 0.3s → 并行总 0.38s（vs 串行 1.2s）

**dry_run vs 真实运行的 Review 时序对比**：
```
dry_run (顺序 mock):     Review → 2 findings (单视角, 无并行, 不调模型)
真实运行 (4视角并行):    ┌─ correctness → findings
                         ├─ security    → findings     ┐ 并行 (~单视角耗时)
                         ├─ quality     → findings     │
                         └─ tests      → findings     ┘
                         合并去重(file:issue) → Finding[]
```

> 设计取舍：**不把整个 `run()` 改成 async**。并行用 `ThreadPoolExecutor` 局部并行（同步 FallbackChain 调用包成并行），最小改动，不破坏 dry_run 的顺序语义。其他阶段（Scope/Fix/TestData/Test/Confidence）保持顺序——它们有依赖（前阶段产出是后阶段输入）。

### 4. 数据流（agent 间结构化通信）

agent 间不传文本，传**结构化 JSON**（解析后写回数据结构）：

```
scope-analyzer     → {scope_report, change_plan}        → RoundResult
code-reviewer      → [{severity,file,category,...}] JSON → list[Finding]
bug-fixer          → [{key,file,status,solution}] JSON   → 写回 Finding.status/solution
test-data-preparer → {sources,coverage,risks} JSON       → TestDataReport
test-runner        → {total,passed,failed,coverage_*} JSON → TestStatus
confidence-evaluator → [{file,issue,confidence,evidence,checklist}] → 写回 Finding
```

`_extract_json` 容错：去 ```` ```json ```` 围栏、按最外层结构符配对（避免 `[{...}]` 误匹配内层）。`_parse_agent_output` 按 agent 名分派到对应数据结构。

### 5. 模型层（FallbackChain，内置）

每个 agent 调用都走 `FallbackChain`：

```
chain = build_chain(agent_name)          # 按 yaml agent_models 段构建
chain.call(prompt, system_prompt=sp)      # 错误分类决定行为:
   ├─ 过载(529)/不可用(503)  → 重试1次在 fallback 模型
   ├─ 模型不存在(404)        → 永久切换到 fallback (不再试原模型)
   └─ 认证(401)/限流(429)/超大/网络 → 立即失败 (不重试)
```

- **中转代理**：`base_url` 指向中转（one-api/litellm/内部网关），`provider` 按中转协议（openai 兼容带 `/v1`，anthropic 格式不带）
- **直连**：不填 `base_url`，按 `provider`（anthropic/openai/bedrock/vertex）
- `${VAR}` 从环境变量读 api_key（避免明文）

### 6. 收敛与防抖

- **收敛检测**：每轮比较 open 总数是否在降；不降 → 升级
- **去重防抖**：已 `fixed` 的 Finding 不重复审查（按 `file:issue` 去重），避免无限循环
- **硬上限**：`max_iterations`（默认5）到顶未通过 → 升级
- **升级阈值**：`escalate_on_new_critical`（默认2）连续 N 轮新 Critical → 升级

### 7. 容错（不静默失败）

| 故障 | 处理 |
|------|------|
| 模型过载/不可用 | FallbackChain 自动 fallback，重试1次 |
| 模型不存在 | 永久切换到 fallback |
| 单视角 Review 失败 | 该视角返回 `[]`，不影响其他 3 视角（隔离） |
| 不收敛/达上限/连续新Critical | **AskUserQuestion 升级**（dry_run 打印，不静默） |
| checkpoint 续跑 | 每轮 JSON 落盘，`--resume` 从下一轮续 |

### 8. 复用的内部实现（不重造轮子）

| 复用 | 来源 | 作用 |
|------|------|------|
| `FallbackChain`/`ModelConfig` | 内置(借鉴 Claude Code) | 多 agent 模型 + 中转/直连 + 错误分类重试 |
| Agent Loop + Stop-Hook 强制收敛 | 内置(借鉴 Claude Code) | Gate 不达标→回 Fix（类 Stop Hook `block`） |
| Compaction 防抖 | 内置(借鉴 Claude Code) | 连续新Critical→升级 |
| Markdown Agent 定义 | 内置(借鉴 Claude Code) | `agents/*.md` 提取 system_prompt |
| Git-First worktree 隔离 | 内置(借鉴 Claude Code) | 多 agent 并行写隔离（配置开关） |

---

## 三、快速开始

```bash
cd loop-engine

# 1. dry_run（默认，无需 API key，演示完整流程并打印 summary）
python run.py src/payment/

# 2. 真实运行（先在 config/qa-loop.yaml 配 agent_models + 设 key）
RELAY_API_KEY=xxx python run.py src/payment/ --no-dry-run

# 3. 断点续跑（从 .qa-checkpoints 继续）
python run.py src/payment/ --resume
```

### 真实运行：端到端步骤

dry_run 跑通后，接入真实模型只需 3 步：

```bash
# 步骤1: 装对应 SDK (按你用的 provider; 中转通常 openai 兼容)
pip install anthropic openai          # 或只装其一

# 步骤2: 配 config/qa-loop.yaml 的 agent_models 段
#   - 中转代理: 填 base_url (指向 one-api/litellm/内部网关)
#   - 直连:     不填 base_url, 按 provider
#   - 每个 agent 可独立配模型 + 最多3个 fallback

# 步骤3: 设 key 并跑
RELAY_API_KEY=xxx python run.py src/payment/ --no-dry-run
```

**真实运行会**：每个 agent 读各自 `.md` 系统提示 → 用 `agent_models` 配的模型 → JSON 结构化通信 → Review 4 视角并行 → 走 fallback 链容错 → 达门禁才收敛。

**退出码**（CI 用）：`0` 收敛通过 / `1` 未通过 / `2` 升级人工（需介入）。

### 命令行参数

| 参数 | 作用 |
|------|------|
| `scope`（位置参数） | 变更范围（文件/目录），默认 `.` |
| `--config PATH` | 配置文件，默认 `config/qa-loop.yaml` |
| `--checkpoint-dir PATH` | checkpoint 落盘目录，默认 `.qa-checkpoints` |
| `--max-iterations N` | 覆盖 `loop.max_iterations` |
| `--no-dry-run` | 真实运行（调用模型） |
| `--resume` | 从最近 checkpoint 续跑 |

### 退出码（CI 判定用）

| 码 | 含义 |
|----|------|
| `0` | 收敛通过 |
| `1` | 未通过（非升级） |
| `2` | 升级人工（需介入） |

---

## 四、配置详解

全部在 `config/qa-loop.yaml`，**改 yaml 不改代码**。

### `loop` — 循环控制
```yaml
loop:
  max_iterations: 5              # 最大循环次数（防失控）
  escalate_on_new_critical: 2    # 连续N轮新Critical → 升级
```

### `gates` — 质量门禁
```yaml
gates:
  no_critical_issues: true       # 无 open Critical
  no_major_issues: false         # 无 open Major（可放宽）
  tests_pass: true               # 测试全过
  coverage:
    enabled: true
    line_pct_min: 80
    branch_pct_min: 70
```

### `agent_models` — 每个 agent 的模型（核心：中转代理/直连）
```yaml
agent_models:
  code-reviewer:
    provider: anthropic
    base_url: "https://your-relay.com"   # 中转代理；不填=直连
    api_key: "${RELAY_API_KEY}"          # 环境变量，避免明文
    model: "claude-sonnet-4-6"
    fallbacks:                            # 最多3个，过载/不可用按序
      - { provider: openai, base_url: "https://your-relay.com/v1", model: "gpt-4o" }
```
- **中转代理**：填 `base_url`（指向你的中转：one-api/litellm/内部网关），`provider` 按中转兼容协议
- **直连**：不填 `base_url`，按 `provider`（anthropic/openai/bedrock/vertex）
- **Fallback**：过载(529)/不可用(503)→重试1次在 fallback；模型不存在(404)→永久切换

### `test_data` — 测试数据来源（4 类源）
```yaml
test_data:
  default_strategy: synthetic
  data_sources:
    db:    { strategy: anonymize, dsn: "${TEST_DB_DSN}", anonymize: true }
    api:   { strategy: replay, cassette_dir: "tests/cassettes" }
    fixtures: { strategy: synthetic, cover_boundary: true }
    mq:                                    # Kafka/RabbitMQ
      broker: kafka
      strategy: real                       # 优先 real; mock/embedded 漏序列化+partition+重平衡
      bootstrap: "${TEST_KAFKA}"
      topics:
        - { name: "order-events", role: "produce" }
        - { name: "payment-results", role: "consume" }
        - { name: "order-events.test-sink", role: "test_sink" }   # 异步断言专用
      schema: { format: avro, registry: "${SCHEMA_REGISTRY}" }
      consumers: { group_isolation: per_test, offset_reset: earliest }
      assertions: { async: true, timeout_ms: 10000 }
  anonymization:
    - { field: "email", rule: "hash" }
    - { field: "payload.user.mobile", rule: "mask", scope: "mq" }   # MQ 消息体嵌套
  lifecycle:
    per_test_isolation: true
    mq_cleanup: purge_after_test
```

### `confidence` — 置信度门禁
```yaml
confidence:
  enabled: false                 # 默认关；启用后所有 fixed 修复须达阈值
  min_threshold: 0.8
  checklist:
    - "根因已定位（非仅修症状）"
    - "修复最小化（无 scope creep）"
    - "覆盖该路径的测试已通过"
    - "无回归风险（相关调用方已检查）"
```

### `escalation` / `context` / `project_overrides`
```yaml
escalation:
  on_repeated_critical: true
  on_max_iterations: true
  ask_user: true                  # 升级必经 AskUserQuestion，不静默失败
context:
  compaction_threshold: 0.8
  checkpoint: true
project_overrides:                 # 项目特定覆盖（取消注释生效）
  coverage: { line_pct_min: 90 }
```

---

## 五、典型场景

| 场景 | 做法 |
|------|------|
| **PR 提交前质量门** | `python run.py .` → 6 阶段全过才允许 merge（CI 看 exit 0） |
| **修一个 bug** | `python run.py src/payment/` → Review 找→Fix→Test 验证 |
| **新功能集成测试** | 配 `test_data.db`/`api` → 自动准备数据再测 |
| **Kafka 流程测试** | `mq.strategy: real` + per-test group + test-sink 异步断言 |
| **强制置信度** | `confidence.enabled: true` → 修复须达 0.8 |
| **关键系统提标准线** | `project_overrides.coverage.line_pct_min: 90` |
| **CI 自动化** | `python run.py . --no-dry-run`，exit 0 通过 / 2 需人工 |

### CI 集成示例
```yaml
# .github/workflows/qa-loop.yml
- run: python run.py . --no-dry-run
  env: { RELAY_API_KEY: "${{ secrets.RELAY }}" }
# exit 0 → PR 可 merge；exit 2 → 需人工介入
```

### 场景配置速查（每个场景的 yaml 要点 + 预期行为）

**① PR 提交前质量门（最常用）**
```yaml
# 要点: 启用真实运行 + 标准门禁; CI 看 exit 码
gates: { no_critical_issues: true, tests_pass: true, coverage: { line_pct_min: 80 } }
# 预期: Review 找问题→Fix→Test 全过→exit 0 才放行 merge
```
```bash
python run.py . --no-dry-run   # CI 里跑, exit 0 通过 / 2 需人工
```

**② 修一个 bug**
```yaml
# 要点: 聚焦变更范围, 允许置信度门禁把关修复质量
loop: { max_iterations: 5 }
confidence: { enabled: true, min_threshold: 0.8 }
# 预期: 多视角 Review 定位→Fix 根因→Test 验证→置信度达标才收敛
```
```bash
python run.py src/payment/      # dry_run 看流程; --no-dry-run 真修
```

**③ 新功能集成测试（含 DB / API / MQ）**
```yaml
# 要点: 4 类数据源都配上, test-runner 真实执行
test_data:
  data_sources:
    db:  { strategy: anonymize, dsn: "${TEST_DB_DSN}" }
    api: { strategy: replay, cassette_dir: "tests/cassettes" }
    mq:  { broker: kafka, strategy: real, bootstrap: "${TEST_KAFKA}" }
# 预期: test-data-preparer 准备好种子/契约/消息→test-runner 跑→报覆盖率
```

**④ Kafka 流程测试（最易 flaky，需异步断言）**
```yaml
# 要点: 真 broker + per-test group + test-sink 异步断言(不 sleep)
test_data.data_sources.mq:
  strategy: real
  topics: [{name:"order-events",role:"produce"},{name:"order-events.test-sink",role:"test_sink"}]
  consumers: { group_isolation: per_test, offset_reset: earliest }
  assertions: { async: true, timeout_ms: 10000 }
# 预期: 不串 offset、确定性、抓序列化/partition 问题
```

**⑤ 强制置信度（关键系统）**
```yaml
# 要点: 启用置信度门禁, 所有 fixed 修复须达阈值
confidence: { enabled: true, min_threshold: 0.8,
  checklist: ["根因已定位","修复最小化","测试通过","无回归"] }
# 预期: 低置信度修复会被 Gate 拦下, 回 Fix 重修
```

**⑥ 关键系统提标准线**
```yaml
# 要点: project_overrides 覆盖默认阈值, 不污染主配置
project_overrides:
  coverage: { line_pct_min: 90, branch_pct_min: 80 }
  confidence: { enabled: true }
```

**⑦ 快速验证配置 / CI smoke（不花钱）**
```bash
python run.py .                 # dry_run, 顺序 mock, 验证编排/收敛/升级逻辑
# 预期: 跑完打印 summary, exit 0/2; 不调模型不花钱
```

### 使用说明（团队上手）

1. **先用 dry_run 验证**：新接项目先 `python run.py .` 看流程跑通、升级路径合理
2. **配模型用中转**：团队统一中转代理（`base_url`），api_key 走 `${VAR}` 环境变量不进 git
3. **按项目调阈值**：用 `project_overrides` 覆盖，不破坏主 yaml
4. **CI 看 exit 码**：0 放行 / 2 需人工（升级）/ 1 失败重跑
5. **断点续跑**：长流程中断用 `--resume`，已修 findings 不重复审查

---

## 六、输出产物

| 产物 | 位置 | 内容 |
|------|------|------|
| Scope | `RoundResult.scope_report/change_plan` | 范围清单 + 方案 |
| Finding[] | `result.final_findings` | 含 confidence/evidence/checklist/solution |
| 修复 | `RoundResult.fixes_applied` | 每条含 solution |
| 测试 | `result.final_test` | TestStatus（pass/fail/覆盖率） |
| 测试数据 | `RoundResult.test_data` | TestDataReport（sources/coverage/risks） |
| 置信度 | `RoundResult.confidences` + 写回 Finding | 每条修复的置信度 |
| 门禁 | `RoundResult.gate_decision` | pass/continue/escalate |
| **每轮** | `.qa-checkpoints/qa-loop-checkpoint.json` | 断点续跑快照 |
| **跨会话记忆** | `.qa-checkpoints/qa-memory.json` | 已修 findings 签名 + 项目约束（重跑去重，借鉴 Claude Code Memory） |
| **最终** | stdout | `result.summary()` |

---

## 七、升级与断点续跑

### 升级路径（3 种触发，都经 AskUserQuestion）
1. **连续 N 轮新 Critical**（`escalate_on_new_critical`，默认 2）
2. **不收敛**（open issues 未降）
3. **达 max_iterations** 未通过

> dry_run 下打印升级信息；生产环境调 AskUserQuestion 征求用户决策（**不静默失败**）。

### 断点续跑
- 每轮结束把 findings/rounds/升级计数落盘 `qa-loop-checkpoint.json`
- `--resume` 从下一轮继续，已知 findings 不重复审查

---

## 八、验收状态（已全部通过）

| 项 | 状态 |
|----|------|
| dry_run 跑通 6 阶段并打印 summary | ✅ exit 0，2 轮收敛 |
| checkpoint + resume 续跑 | ✅ 从下一轮继续 |
| 升级路径（连续新Critical） | ✅ 触发 AskUser |
| 真实运行（`--no-dry-run`） | ✅ `_invoke_agent` 接通：读 `.md` 系统提示 + FallbackChain 调用 + JSON 解析 |
| **多视角并行 Review** | ✅ 真实运行 4 视角并行（ThreadPoolExecutor，0.38s vs 串行 1.2s） |
| 改 yaml 切中转代理 | ✅ build_chain 读 agent_models |
| MQ 消息源接入 | ✅ sources 含 mq_message |
| 契约不破坏 | ✅ 新字段全有默认值 |

---

## 九、排错 FAQ

| 问题 | 解法 |
|------|------|
| `ModuleNotFoundError: qa_loop` | 未从项目目录运行；确保 `cd loop-engine` 或 run.py 已把脚本目录加入 sys.path |
| `build_chain` 返回 None | `config/qa-loop.yaml` 缺 `agent_models` 段，或 `fallback_chain.py` 不在项目目录 |
| dry_run 永不收敛 | 检查 mock 逻辑或 `max_iterations`；真实场景看升级输出 |
| 中转代理 401 | `${VAR}` 未设环境变量，或 key 错（auth 立即失败不重试） |
| 升级未触发 | 检查 `escalate_on_new_critical` 与 review 是否每轮返回新 critical |
| MQ 测试 flaky | 检查 `group_isolation: per_test` + 用 test-sink 异步断言（别 sleep） |
| 重跑重复报已修 bug | `.qa-checkpoints/qa-memory.json` 被删/未生成；确认 `--checkpoint-dir` 可写 |

---

## 借鉴 Claude Code 的三大机制（现状说明）

Claude Code 的 Memory / Compaction / Skill 渐进加载对 loop 的借鉴价值**不均等**——按边际收益落地：

### 1. Memory（已落地，高价值 ✅）
**痛点**：跨会话重跑 loop 时，把上次已修的 bug 又报一遍（浪费 + 误导）。
**落地**：`.qa-memory.json` 持久化已修 findings 签名（`file:issue`）+ 项目约束。Review 阶段用 memory 过滤已知已修，loop 结束把新 fixed 签名写回。
**验证**：第2次跑显示「跨会话 memory: 跳过 2 已知已修，Found 0 new」。

### 2. Compaction（未落地，边际收益低 ⚠️）
**为何不做**：Claude Code 的 compaction 针对"单会话对话历史无限增长"。但 loop 的 `_invoke_agent` 每次**独立 messages**（不累积单 session），不像 Chat 那样膨胀；真正累积的 `findings` 通常几十条，不爆。套用 compaction 会让 `final_findings` 失真。
**可选路径**：若 findings 超阈值（如 50+），轮间把早期 fixed 摘要化（只留签名+status）——默认关，按需在 `context.compaction_threshold` 下启用。

### 3. Skill 渐进加载（部分借鉴，边际收益中低 ⚠️）
**为何不全做**：Claude Code 渐进加载是应对"装 50 个技能"（描述总和可能爆上下文）。loop 只有 6 个 agent，`.md` 都 <2k 字，全量读开销可忽略。
**已借鉴**：agent `.md` 的 body 作为 system_prompt（核心方法论常驻），可引用 `references/*.md` 按需 Read（confidence-evaluator 的详细 checklist 可外置）。留扩展点，不强推。

> **设计原则**（karpathy）：借鉴机制要看它**解决的真实痛点**，而非"别人有我也加"。Memory 解决重跑去重（真痛点，落地）；Compaction/Skill 渐进在 loop 结构下收益低，诚实标注不做。

---

## 附：6 个 Agent 的模型配置一览

| Agent | 推荐模型 | 理由 |
|-------|---------|------|
| scope-analyzer | gpt-4o-mini | 快，省成本 |
| code-reviewer | claude-sonnet-4-6 | 审查需强模型 |
| bug-fixer | claude-sonnet-4-6 | 修复需准确性 |
| test-data-preparer | gpt-4o-mini | 写文件，非深度推理 |
| test-runner | gpt-4o-mini | 执行+解析，快即可 |
| confidence-evaluator | claude-sonnet-4-6 | 评估需深度推理 |

> 全部在 yaml `agent_models` 段，改 yaml 即切，不改代码。

---

## 复用的内部实现（不重造轮子）

| 复用 | 来源 | 作用 |
|------|------|------|
| `FallbackChain`/`ModelConfig` | 内置(借鉴 Claude Code) | 多 agent 模型 + 中转/直连 + 错误分类重试 |
| `Finding`/`TestStatus`/`QualityGates` | 内置(借鉴 Claude Code) | 共享数据结构（只加字段不破坏契约） |
| Agent Loop + Stop-Hook 强制收敛 | 内置(借鉴 Claude Code) | Gate 不达标→回 Fix |
| Compaction 防抖 | 内置(借鉴 Claude Code) | 连续新Critical→升级 |
| Markdown Agent 定义 | 内置(借鉴 Claude Code) | agents/*.md 约定 |
| Git-First worktree 隔离 | 内置(借鉴 Claude Code) | 多 agent 并行写隔离 |

---

*6 阶段闭环 · 4 类数据源 · 6 个可独立配模型的 agent · 升级必经人工 · 断点可续跑。*
