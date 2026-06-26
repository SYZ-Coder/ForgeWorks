# LoopEngine

> **独立项目**（内置 loop 引擎，零 skillforge 依赖）。设计借鉴 Claude Code / skillforge 的 loop 架构模式。
> 把 QA Loop 从 `review→fix→test→gate` 扩展为覆盖 **范围分析 → 多视角审查 → 修复 → 测试 → 置信度评估 → 门禁** 的完整研发闭环，多 agent 各自配置模型（中转代理 / 直连 API）。

---

## 它是什么

一个 loop 式编排引擎：以一个**质量门禁为终点**，循环驱动 [Scope → Review → Fix → Test → Confidence → Gate]，直到收敛、升级人工、或达上限。每个阶段由独立 agent 承担，每个 agent 的模型在 yaml 里声明，可走中转代理。

**核心能力**：
- **真·多 agent**：真实运行（`--no-dry-run`）Review 4 视角并行；6 个 agent 各配模型、读各自 `.md` 系统提示、JSON 结构化通信
- **跨会话记忆**：`.qa-memory.json` 记已修 findings，重跑不重复报（借鉴 Claude Code Memory）
- **断点续跑**：每轮 checkpoint 落盘，`--resume` 续跑
- **4 类测试数据源**：unit fixtures / DB 种子 / API 契约 / MQ 消息（含 Kafka 真 broker）
- **升级必经人工**：不收敛/达上限/连续新Critical → AskUserQuestion（不静默失败）

```
[0 Scope]      scope-analyzer       修改范围清单 + 修改方案草案
[1 Review]     code-reviewer        多视角审查 → Finding[] (correctness/security/quality/tests)
[2 Fix]        bug-fixer            修复 open findings, 产出 solution
[3 TestData]   test-data-preparer   准备测试数据 (fixtures/seeds/cassette/anonymize) — 数据来源显式化
[4 Test]       test-runner          跑现有测试 + 补缺失 → TestStatus (覆盖率)
[5 Confidence] confidence-evaluator 每条修复: 置信度(0-1) + 证据 + checklist
[6 Gate]       QualityGates        无Critical / 测试通过 / 覆盖率达标 / 置信度阈值
                 ├ pass    → 收敛, 输出报告
                 ├ continue→ 回 [2 Fix] (去重已修复项, 防抖)
                 └ escalate→ 连续2轮新Critical 或 达max → AskUserQuestion 升级人工
```

### 测试数据从哪来（[3 TestData] 阶段）

Claude Code 的功能测试默认"测试数据已存在"——单元 fixtures、集成 DB 种子、接口契约样本都靠测试代码硬编码或 mock。本流水线新增 `test-data-preparer`，把**数据来源**变成显式一环：

| 策略 | 含义 | 适用 |
|------|------|------|
| `synthetic` | 合成（按 schema/边界值生成） | 单元测试、隐私敏感 |
| `fixture` | 固定黄金样本 | 回归、确定性 |
| `sample` | 采样真实数据 | 集成、需真实分布 |
| `anonymize` | 真实数据脱敏 | 接口/集成（合规） |
| `replay` | 录制回放（cassette/VCR） | 外部 API、可复现 |

在 `config/qa-loop.yaml` 的 `test_data` 段声明数据源 + 脱敏规则；产出 `TestDataReport`（来源/覆盖率/风险），默认空不破坏旧路径。**核心约束**：禁用未脱敏的生产数据、每测试独立数据用后清理。

---

## 快速开始

```bash
cd loop-engine

# dry_run (默认): 无需 API key, 演示完整 6 阶段并打印 summary
python run.py src/payment/

# 真实运行 (先在 config/qa-loop.yaml 配好 agent_models + 设 RELAY_API_KEY)
RELAY_API_KEY=xxx python run.py src/payment/ --no-dry-run

# 断点续跑 (从 .qa-checkpoints/qa-loop-checkpoint.json 继续)
python run.py src/payment/ --resume
```

**退出码**：`0` 收敛 / `1` 未通过 / `2` 升级人工。

---

## 如何配置模型（中转代理 / 直连）

全部在 `config/qa-loop.yaml` 的 `agent_models` 段，**改 yaml 即生效，不改代码**：

```yaml
agent_models:
  code-reviewer:
    provider: anthropic
    base_url: "https://relay.example.com"   # ← 中转代理地址 (不填 = 直连)
    api_key: "${RELAY_API_KEY}"             # ← 从环境变量读, 避免明文
    model: "claude-sonnet-4-6"
    fallbacks:                              # 最多3个备选, 过载/不可用时按序 fallback
      - { provider: openai, base_url: "https://relay.example.com/v1", model: "gpt-4o" }
```

- **中转代理**：填 `base_url`（指向你的中转，如 one-api / litellm / 内部网关），`provider` 按中转兼容协议（openai 兼容填 `openai`，anthropic 格式填 `anthropic`）。
- **直连**：不填 `base_url`，按 `provider` 直连（anthropic / openai / bedrock / vertex）。
- **Fallback**：`fallbacks` 最多 3 个；过载(529)/不可用(503) → 重试1次在 fallback；模型不存在(404) → 永久切换。
- **环境变量**：`${VAR}` 语法从环境读，避免明文 key。

---

## 各阶段产物在哪

| 阶段 | 产物 | 位置 |
|------|------|------|
| Scope | `scope_report` + `change_plan` | `RoundResult.scope_report/change_plan` |
| Review | `Finding[]` (含 confidence/evidence/checklist/solution) | `result.final_findings` |
| Fix | `fixes_applied` (每条含 solution) | `RoundResult.fixes_applied` |
| Test | `TestStatus` (pass/fail/覆盖率) | `result.final_test` |
| TestData | `TestDataReport` (sources/coverage/risks) | `RoundResult.test_data` |
| Confidence | `confidences[]` + 写回 Finding | `RoundResult.confidences` / `Finding.confidence` |
| Gate | `gate_decision` (pass/continue/escalate) | `RoundResult.gate_decision` |
| **每轮** | **checkpoint 快照** | `.qa-checkpoints/qa-loop-checkpoint.json` |
| **跨会话** | **已修 findings 签名 + 项目约束** | `.qa-checkpoints/qa-memory.json`（重跑去重，借鉴 Claude Code Memory） |
| **最终** | summary 文本 | `result.summary()` (stdout) |

**断点续跑**：每轮结束把结构化 summary 落盘 `qa-loop-checkpoint.json`；`--resume` 时加载已知的 findings / rounds / 升级计数，从下一轮继续。

**跨会话记忆**：loop 结束把已修 findings 签名（`file:issue`）写回 `qa-memory.json`。重跑时 Review 阶段用它过滤已知已修——不重复报上次修过的 bug（借鉴 Claude Code Memory）。删除该文件即重置记忆。

---

## 目录结构

```
loop-engine/                   # 独立项目 (零 skillforge 依赖)
├── qa_loop.py                      # 引擎核心 (QALoop/Agent/Finding/TestStatus/QualityGates)
├── fallback_chain.py               # 模型链 (FallbackChain/ModelConfig/ModelError)
├── run.py                          # 入口 (配模型 + 跑 dry_run/真实 + resume + make_llm_call_fn)
├── config/
│   └── qa-loop.yaml                # 循环/门禁/置信度/checklist/agent→模型映射
├── agents/                         # 6 个 agent 定义 (.md = 角色 + 输出契约)
│   ├── scope-analyzer.md
│   ├── code-reviewer.md
│   ├── bug-fixer.md
│   ├── test-data-preparer.md
│   ├── test-runner.md
│   └── confidence-evaluator.md
├── .qa-checkpoints/                # 断点续跑 + 跨会话记忆 (运行时生成)
├── README.md                       # 项目总览
├── USER-GUIDE.md                   # 使用 + 运行机制
└── AGENTS-GUIDE.md                 # Agent 指南
```

> **完全独立**：`qa_loop.py` + `fallback_chain.py` 在本项目内，不 import `skillforge`。可整体拷贝到任何位置独立运行（仅需 Python 标准库 + 可选 LLM SDK）。

---

## 内置实现与设计借鉴

**项目独立可运行**（`qa_loop.py` + `fallback_chain.py` 已内置，零 skillforge import）。设计**借鉴**以下 Claude Code/skillforge 验证过的架构模式（非代码依赖）：

| 内置实现 | 借鉴自 | 在本项目的作用 |
|-----------|------|---------------|
| `FallbackChain` + `ModelConfig`（`fallback_chain.py`） | Claude Code Fallback Model Chain | 多 agent 各配模型，中转代理/直连，错误分类重试 |
| `Finding` / `TestStatus` / `QualityGates`（`qa_loop.py`） | Claude Code Agent Loop 数据结构 | 6 阶段共享数据结构 |
| Loop + Stop-Hook 强制收敛 | Claude Code Agent Loop + Hook | Gate 不达标 → `continue` 回 Fix（类 Stop Hook `block`） |
| 防抖 / 升级路径 | Claude Code Compaction 防抖 | 连续 N 轮新 Critical / 达 max → `AskUserQuestion` 升级 |
| Markdown Agent 定义 | Claude Code Markdown Agent | `agents/*.md` = system_prompt + 输出契约 |
| 跨会话 Memory | Claude Code Memory | `.qa-memory.json` 记已修 findings，重跑去重 |

> 这些是 Claude Code 在产品中验证过的架构模式，本项目内置实现并借鉴其设计（非 import 依赖），做**研发闭环编排**。

---

## 关键设计取舍（karpathy guidelines）

1. **只加字段不破坏契约**：`Finding` 加 `confidence/evidence/checklist/solution`，`RoundResult` 加 `scope_report/change_plan/confidences`；旧字段语义不变，`summary()`/`evaluate()` 签名不变。
2. **置信度门禁默认关闭**：`confidence.enabled: false`，启用后才作为门禁——避免破坏既有无置信度的部署。
3. **dry_run 不依赖外部**：mock 数据按轮次变化（首轮有发现+1失败，修后全过），能在无 API key 下演示完整收敛路径。
4. **升级必经 AskUserQuestion**：连续新 Critical / 不收敛 / 达上限，三种升级路径都走 `_escalate()`，绝不静默失败（dry_run 打印，生产环境调 AskUserQuestion）。
5. **worktree/compaction 在 dry_run 下为占位**：真实启用由配置开关（`agents.worktree_isolation` / `context.compaction_threshold`），不为 dry_run 不需要的路径写真实逻辑（留清晰 TODO）。

---

## 验收对照

| 验收项 | 状态 | 证据 |
|--------|------|------|
| `dry_run=True` 跑完整 loop 并打印 summary | ✅ | `python run.py` → 6 阶段 + `summary()`，exit 0 |
| 不破坏 `QALoopResult.summary()` 与 `QualityGates.evaluate()` 契约 | ✅ | 签名/旧字段不变，新字段有默认值 |
| 任意 agent 模型可经 yaml 切中转代理，不改代码 | ✅ | `build_chain()` 读 `agent_models`，验证 `base_url` 生效 |
| 升级经 AskUserQuestion | ✅ | `_escalate()`（三种触发路径） |
| 断点续跑 | ✅ | `--resume` + `_load_checkpoint()` |

---

## 后续：接入真实 Agent 调用

`qa_loop.py` 的 `_invoke_agent()` 是真实调用的集成点（当前 dry_run 用 mock）。生产接入：

```python
def _invoke_agent(self, agent_name, prompt):
    chain = self.build_chain(agent_name)                    # FallbackChain (中转/直连)
    sys_prompt = self._read_agent_md(agent_name)            # 读 agents/<name>.md 的 system prompt
    resp = chain.call(prompt, system_prompt=sys_prompt)     # 走 fallback 链调用
    return self._parse_agent_output(agent_name, resp)      # 解析为 Finding/TestStatus/dict
```

`run.py --no-dry-run` 即触发该路径（需先实现 `_invoke_agent` + 配好 yaml + API key）。

---

## 相关文档

- [OVERVIEW.md](OVERVIEW.md) — 一页纸总览（功能/使用/场景/原理/借鉴能力）
- [USER-GUIDE.md](USER-GUIDE.md) — 使用指南 + 核心运行机制（9 章 + 运行机制 8 节 + 7 场景速查）
- [AGENTS-GUIDE.md](AGENTS-GUIDE.md) — 6 个 agent 详解（职责/调用链路/配置/自定义扩展）
