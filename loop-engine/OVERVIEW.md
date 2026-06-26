# LoopEngine 总览（一页纸）

> 独立、自包含的研发闭环 loop 引擎。6 个真正的 Agent 对象 + 4 类测试数据源 + 并行审查 + 跨会话记忆 + 断点续跑。借鉴 Claude Code 架构模式，**内置实现，零 skillforge 依赖**。
>
> 入口文档。详细见：[README.md](README.md) / [USER-GUIDE.md](USER-GUIDE.md)（使用+运行机制）/ [AGENTS-GUIDE.md](AGENTS-GUIDE.md)（agent 详解）。

---

## 一、有哪些功能

### 6 阶段研发闭环
```
[0 Scope]→[1 Review]→[2 Fix]→[3 TestData]→[4 Test]→[5 Confidence]→[6 Gate]
                                                                      │
                              pass ← ────────────────────────────────┤
                              continue → 回 [2 Fix]（去重防抖）
                              escalate → AskUserQuestion（不静默失败）
```

| 能力 | 说明 |
|------|------|
| **真正的多 Agent 对象** | 6 个 `Agent` 类实例，各配模型，可独立 `qa.agent(name).run()` |
| **多视角并行审查** | Review 4 视角（correctness/security/quality/tests）并行 |
| **4 类测试数据源** | unit fixtures / DB 种子 / API 契约 / MQ 消息（含 Kafka 真 broker） |
| **模型层 fallback** | 每 agent 独立模型 + 中转代理/直连，错误分类自动重试 |
| **跨会话记忆** | `.qa-memory.json` 记已修 findings，重跑不重复报 |
| **断点续跑** | 每轮 checkpoint 落盘，`--resume` 续跑 |
| **升级必经人工** | 不收敛/达上限/连续新Critical → AskUserQuestion |
| **质量门禁** | 无 Critical / 测试过 / 覆盖率达标 / 置信度阈值 |

---

## 二、如何使用

### 命令行（3 种模式）
```bash
cd loop-engine

# 1. dry_run（默认，无需 API key）
python run.py src/payment/

# 2. 真实运行（装 SDK + 配 yaml + 设 key）
pip install anthropic openai
RELAY_API_KEY=xxx python run.py src/payment/ --no-dry-run

# 3. 断点续跑
python run.py src/payment/ --resume
```
退出码：`0` 收敛 / `1` 未通过 / `2` 升级人工（CI 用）。

### 独立调用某个 agent（不走整个 loop）
```python
from qa_loop import QALoop
from run import make_llm_call_fn

qa = QALoop(config_path="config/qa-loop.yaml",
            agent_md_dir="agents", call_fn=make_llm_call_fn())
findings = qa.agent("code-reviewer").run("review src/x")   # 真正的 agent 对象
```

### 配置（改 yaml 不改代码）
| 配置段 | 控制 |
|--------|------|
| `agent_models` | 每 agent 模型（中转代理 base_url 或直连） |
| `test_data` | 4 类数据源 + 脱敏 + 生命周期 |
| `gates` | 质量门禁（critical/测试/覆盖率） |
| `confidence` | 置信度阈值 + checklist |
| `project_overrides` | 项目特定覆盖 |

---

## 三、应用于哪些场景

| 场景 | 做法 |
|------|------|
| **PR 提交前质量门** | `python run.py .` CI 跑，exit 0 才放行 merge |
| **修一个 bug** | Review 定位→Fix 根因→Test 验证闭环 |
| **新功能集成测试** | 配 DB/API/MQ 数据源，自动准备再测 |
| **Kafka 流程测试** | 真 broker + per-test group + 异步断言 |
| **关键系统加固** | confidence 门禁 + 覆盖率提至 90% |
| **CI 自动化质量门** | `--no-dry-run`，exit 码判定 |

---

## 四、工作原理和机制

### 执行模型
- **dry_run**（默认）：顺序 mock，验证编排/收敛/升级逻辑（不调模型）
- **真实运行**（`--no-dry-run`）：多 agent + Review 4 视角并行

### 单轮时序
```
[0 Scope] 首轮: scope-analyzer → scope_report + change_plan
[1 Review] 真实时: correctness/security/quality/tests 4 视角【并行】→ 合并去重 Finding[]
[2 Fix]    bug-fixer 逐条 open Finding → 修复 + 写回 solution/status
[3 TestData] test-data-preparer → TestDataReport(4 类数据源)
[4 Test]    test-runner 真实执行测试 → TestStatus(pass/fail/覆盖率)
[5 Confidence] confidence-evaluator → 每条 fixed Finding 置信度+证据+checklist
[6 Gate]    QualityGates → pass / continue(回[2]) / escalate(AskUser)
```

### 核心机制
1. **多 Agent 对象**：`Agent` = `.md`角色 + 模型链 + 解析；`_invoke_agent` 统一走 `agent.run()`
2. **结构化通信**：agent 间传 JSON（`_extract_json` 容错），写回数据结构
3. **FallbackChain 错误分类**：过载(529)→重试1次；模型不存在(404)→永久切换；认证/限流→立即失败
4. **收敛防抖**：去重（本轮+跨会话 memory）+ max_iterations + 升级阈值
5. **真实执行**：test-runner 用 Bash 真跑测试，不编造结果

### dry_run vs 真实 Review 时序对比
```
dry_run:    Review → 2 findings (单视角, 无并行, 不调模型)
真实运行:    ┌─ correctness ┐
            ├─ security    ├── 并行 (~单视角耗时)
            ├─ quality     │
            └─ tests       ┘
            合并去重 → Finding[]
```

---

## 五、采用 Claude Code 哪些能力（设计借鉴，代码内置独立）

| 借鉴的 Claude Code 能力 | 在本项目的作用 |
|----------------------|---------------|
| **Agent Loop + Stop Hook 强制收敛** | Gate 不达标→`continue` 回 Fix（类 Stop Hook `block`） |
| **Markdown Agent 定义** | `agents/*.md` = 角色 + system_prompt + 输出契约 |
| **多视角并行审查** | Review 4 视角 ThreadPoolExecutor 并行 |
| **Fallback Model Chain** | 多模型 + 中转代理 + 错误分类重试 |
| **跨会话 Memory** | `.qa-memory.json` 记已修 findings，重跑去重 |
| **Compaction 防抖思想** | 连续新Critical/不收敛→升级（不无限循环） |
| **asyncRewake 不静默失败** | 升级必经 AskUserQuestion |

> **独立声明**：本项目**内置** `qa_loop.py` + `fallback_chain.py`，零 skillforge import 依赖。设计借鉴上述 Claude Code 模式，但代码已内置独立。可整体拷贝到任意位置运行（仅需 Python 标准库 + 可选 LLM SDK）。

---

## 项目结构

```
loop-engine/                   # 独立项目 (零 skillforge 依赖)
├── qa_loop.py                      # 引擎核心 (QALoop/Agent/Finding/TestStatus/QualityGates)
├── fallback_chain.py               # 模型链 (FallbackChain/ModelConfig/ModelError)
├── run.py                          # 入口 (make_llm_call_fn + dry_run/真实/resume)
├── config/qa-loop.yaml             # 循环/门禁/置信度/checklist/agent→模型映射
├── agents/                         # 6 个 agent 定义 (.md = 角色 + 输出契约)
│   ├── scope-analyzer.md
│   ├── code-reviewer.md
│   ├── bug-fixer.md
│   ├── test-data-preparer.md
│   ├── test-runner.md
│   └── confidence-evaluator.md
├── .qa-checkpoints/                # checkpoint + 跨会话 memory (运行时生成)
├── README.md                       # 项目总览
├── USER-GUIDE.md                   # 使用 + 运行机制 (9章 + 运行机制8节)
├── AGENTS-GUIDE.md                 # Agent 详解 (职责/机制/配置/扩展)
└── OVERVIEW.md                     # 本文档 (一页纸总览)
```

---

## 6 个 Agent 速查

| 阶段 | Agent | 职责 | 推荐模型 |
|------|-------|------|---------|
| `[0 Scope]` | scope-analyzer | 修改范围 + 方案 | gpt-4o-mini（快） |
| `[1 Review]` | code-reviewer | 多视角并行审查 → Finding[] | claude-sonnet-4-6（强） |
| `[2 Fix]` | bug-fixer | 根因修复 + solution | claude-sonnet-4-6 |
| `[3 TestData]` | test-data-preparer | 4 类数据源准备 | gpt-4o-mini |
| `[4 Test]` | test-runner | 真实跑测试 + 覆盖率 | gpt-4o-mini |
| `[5 Confidence]` | confidence-evaluator | 修复置信度 + checklist | claude-sonnet-4-6 |

---

*一页纸：6 阶段闭环 · 4 类数据源 · 6 个真正 Agent 对象 · 并行审查 · 跨会话记忆 · 断点续跑 · 升级必经人工 · 内置独立。*
