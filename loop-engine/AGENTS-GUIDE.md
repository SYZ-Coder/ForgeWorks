# Loop Agent 指南

> loop-engine 的 6 个 agent：职责 / 运行机制 / 配置 / 扩展。
> 与 [OVERVIEW.md](OVERVIEW.md)（一页纸总览）、[README.md](README.md)（项目总览）、[USER-GUIDE.md](USER-GUIDE.md)（使用+核心运行机制）、[AGENT-ENHANCEMENTS.md](AGENT-ENHANCEMENTS.md)（方法论注入详解）互补——本文聚焦 **agent 维度**。

---

## 目录

- [一、6 个 Agent 总览](#一6-个-agent-总览)
- [二、逐个 Agent 详解](#二逐个-agent-详解)
- [三、Agent 运行机制](#三agent-运行机制)
- [四、配置 Agent 模型](#四配置-agent-模型)
- [五、Agent 间数据流](#五agent-间数据流)
- [六、扩展：自定义 Agent](#六扩展自定义-agent)

---

## 一、6 个 Agent 总览

| 阶段 | Agent | 职责 | 工具权限 | 推荐模型 |
|------|-------|------|---------|---------|
| `[0 Scope]` | scope-analyzer | 修改范围 + 方案草案 | 只读(git/Read/Grep) | gpt-4o-mini（快） |
| `[1 Review]` | code-reviewer | 多视角审查 → Finding[] | 只读 | claude-sonnet-4-6（强） |
| `[2 Fix]` | bug-fixer | 修复 open findings | 可写(Read/Edit/Write) | claude-sonnet-4-6 |
| `[3 TestData]` | test-data-preparer | 准备测试数据(4类源) | 可写+脚本 | gpt-4o-mini |
| `[4 Test]` | test-runner | 真实跑测试+覆盖率 | 测试命令受限 | gpt-4o-mini |
| `[5 Confidence]` | confidence-evaluator | 修复置信度+checklist | 只读+测试命令 | claude-sonnet-4-6 |

**设计原则**：
- **最小权限**：reviewer 只读（不会改坏代码），fixer 可写但限定命令，test-runner 只能跑测试命令
- **模型分层**：深度推理用强模型（review/fix/confidence），执行用快模型（scope/data/test）省钱
- **结构化通信**：agent 间传 JSON 不传文本
- **真实并行**：code-reviewer 4 视角并行调用（真实运行）

---

## 二、逐个 Agent 详解

### 1. scope-analyzer（范围分析）
- **位置**：`agents/scope-analyzer.md`
- **做什么**：分析变更范围（git diff/目录）→ 修改范围清单 + 修改方案草案
- **输入**：change_scope
- **输出**：`{scope_report, change_plan}`
- **只首轮运行**（iteration==1）
- **guardrail**：只读，不改代码，不做 review

### 2. code-reviewer（多视角审查）
- **位置**：`agents/code-reviewer.md`
- **做什么**：从 correctness/security/quality/tests **某一视角**审查，返回高置信 findings
- **输入**：scope + 视角（prompt 焦点）
- **输出**：`[{severity, file, category, issue, impact, fix_hint}]`
- **★ 真实运行 4 视角并行**（ThreadPoolExecutor，合并去重）
- **guardrail**：只报当前视角 + 置信度≥80，跳过预存/linter 问题

### 3. bug-fixer（修复）
- **位置**：`agents/bug-fixer.md`
- **做什么**：对 open findings 产出**最小根因修复**（非症状）+ solution
- **输入**：findings JSON
- **输出**：`[{key, file, status, solution}]`（status: fixed/skipped/escalated）
- **写回**：`Finding.status` + `Finding.solution`
- **guardrail**：修根因不修症状、最小改动、不 scope creep、标记 false positive 不静默丢

### 4. test-data-preparer（测试数据准备）
- **位置**：`agents/test-data-preparer.md`
- **做什么**：把"测试数据从哪来"显式化——选策略、生成数据、报风险
- **输入**：scope
- **输出**：`{sources, coverage, risks}` → `TestDataReport`
- **5 种数据来源策略**：synthetic / fixture / sample / anonymize / replay
- **4 类数据源**：unit_fixture / db_seed / api_cassette / mq_message
- **MQ 专项**：真 broker + per-test group 隔离 + 异步断言（不 sleep）
- **guardrail**：禁用未脱敏生产数据、每测试独立数据用后清理、不跑测试

### 5. test-runner（测试执行）
- **位置**：`agents/test-runner.md`
- **做什么**：**真实执行**测试命令 + 测覆盖率，报 pass/fail
- **输入**：scope
- **输出**：`{total, passed, failed, skipped, coverage_line, coverage_branch, failures}` → `TestStatus`
- **★ 真实执行**：用 Bash 真跑（jest/pytest/go test...），**绝不编造结果**
- **guardrail**：范围聚焦变更、不静默跳过、缺数据报错不跳过

### 6. confidence-evaluator（置信度评估）
- **位置**：`agents/confidence-evaluator.md`
- **做什么**：对每条 fixed finding 打置信度(0-1) + 证据 + checklist
- **输入**：fixed findings JSON
- **输出**：`[{file, issue, confidence, evidence, checklist}]`
- **写回**：`Finding.confidence/evidence/checklist`
- **置信度校准**：0.9-1.0 根因修复+测试过+无回归；0.4 以下须让 gate fail
- **guardrail**：证据必引 file:line/测试结果（不靠直觉）、只评不改

---

## 三、Agent 运行机制

### 真正的 Agent 对象（封装、可独立调用）

每个 agent 是一个**真正的对象**（`Agent` 类），封装角色 + 模型链 + 解析，**可独立 `run`、可复用、可单独测试**，不必走整个 loop：

```python
qa = QALoop(config_path="config/qa-loop.yaml",
            agent_md_dir="agents", call_fn=make_llm_call_fn())

reviewer = qa.agent("code-reviewer")     # 拿到真正的 agent 对象
findings = reviewer.run("review src/x")  # 独立调用! 不必走整个 loop
```

**Agent 对象 = 4 部分封装**：
| 部分 | 来源 | 作用 |
|------|------|------|
| `system_prompt` | 读 `agents/<name>.md` body | 这个 agent 的角色/人格（方法论+契约+guardrail） |
| `chain` | 按 yaml `agent_models` 构建 | 用什么 LLM（中转/直连 + fallback） |
| `parser` | 模块级 `parse_output(name, text)` | 返回的 JSON 解析成对应数据结构 |
| `run(prompt)` | 以上三者组合 | 一次完整 agent 调用 |

> 懒构建：`qa.agent(name)` 首次取时才读 `.md` + build chain + 缓存。

### 调用链路（loop 内 & 独立调用 统一）
```
独立:   qa.agent("code-reviewer").run(prompt)
loop内: _run_reviewer → _invoke_agent("code-reviewer", prompt)
                          └─ self.agent(name).run(prompt)   # 统一走 Agent 对象
```
`_invoke_agent` 现在只是 `self.agent(name).run(prompt)` 的薄封装——loop 内和独立调用走**同一个 Agent 对象**。

### 调用方式（dry_run vs 真实）
- **dry_run**：`_run_xxx` 返回 mock（不调 agent 对象，验证编排逻辑）
- **真实**：`_run_xxx` → `_invoke_agent` → `agent.run()`（读 `.md` + 调模型 + 解析）

### 多视角并行（仅 code-reviewer）
```
_run_multi_perspective_review(scope)
  ThreadPoolExecutor(4):
    ├─ correctness → _invoke_agent("code-reviewer", "...correctness perspective...")
    ├─ security
    ├─ quality
    └─ tests
  合并去重(file:issue) → Finding[]
```
- 同一 code-reviewer agent，4 个不同 prompt 焦点
- 实测：4×0.3s → 并行 0.38s（vs 串行 1.2s）
- 单视角失败隔离（返回 `[]`，不影响其他）

### JSON 解析容错
`_extract_json`：去 ```` ```json ```` 围栏、按**最外层结构符**配对（避免 `[{...}]` 误匹配内层）。
`_parse_agent_output` 按 agent 名分派 → 对应数据结构。

---

## 四、配置 Agent 模型

全在 `config/qa-loop.yaml` 的 `agent_models` 段，**改 yaml 不改代码**：

```yaml
agent_models:
  code-reviewer:
    provider: anthropic                 # anthropic / openai / custom / bedrock / vertex
    base_url: "https://your-relay.com"  # 中转代理; 不填=直连
    api_key: "${RELAY_API_KEY}"         # 环境变量, 避免明文
    model: "claude-sonnet-4-6"
    fallbacks:                          # 最多3个, 过载/不可用按序
      - { provider: openai, base_url: "https://your-relay.com/v1", model: "gpt-4o" }
```

- **中转代理**：填 `base_url`（one-api/litellm/内部网关），`provider` 按中转协议（openai 兼容带 `/v1`，anthropic 格式不带）
- **直连**：不填 `base_url`，按 `provider`
- **Fallback**：过载(529)/不可用(503)→重试1次在 fallback；模型不存在(404)→永久切换；认证/限流→立即失败

**SDK**：`run.py` 的 `make_llm_call_fn()` 按 provider import 对应 SDK（`pip install anthropic`/`pip install openai`）。

---

## 五、Agent 间数据流

```
scope-analyzer    → {scope_report, change_plan}         → RoundResult
code-reviewer     → [{Finding...}] JSON                 → list[Finding] (合并去重)
bug-fixer         → [{key,file,status,solution}] JSON    → 写回 Finding.status/solution
test-data-preparer→ {sources,coverage,risks} JSON        → TestDataReport
test-runner       → {total,passed,...} JSON              → TestStatus
confidence-eval   → [{file,issue,confidence,...}] JSON   → 写回 Finding.confidence/...
```

**跨会话去重**（借鉴 Claude Code Memory）：
- loop 结束把 fixed findings 签名（`file:issue`）写回 `.qa-memory.json`
- Review 阶段用它过滤已知已修 → 重跑不重复报

---

## 六、扩展：自定义 Agent

### 加一个新 agent（3 步）

**1. 写 `.md` 定义**（`agents/<name>.md`，沿用格式）：
```markdown
---
name: my-agent
description: Use this agent when ...   # 触发/职责
model: inherit
color: green
tools: Read, Grep                       # 最小权限
---
You are ... ## Process ... ## Output Format (JSON 契约) ...
```

**2. 在 `qa_loop.py` 加 runner**：
```python
def _run_my_agent(self, scope, dry_run):
    if dry_run:
        return {...mock...}
    return self._invoke_agent("my-agent", f"... {scope}")

# __init__ 的 _agent_runners 注册:
"my-agent": self._run_my_agent,
```

**3. 在 yaml 配模型 + 阶段**：
```yaml
agent_models:
  my-agent: { provider: openai, base_url: "...", api_key: "${KEY}", model: "gpt-4o-mini" }
phases: [..., my-agent, ...]   # 插到 loop 流程的合适位置
```

### 自定义要点
- **输出必须是 JSON**（`_extract_json` 解析）——`.md` 的 Output Format 写清 JSON schema
- **`_parse_agent_output` 加分派**：新 agent 若返回特殊结构，加一个分支解析
- **最小权限 tools**：只给该 agent 需要的工具
- **system_prompt 即 `.md` body**：把方法论/guardrail/输出契约写进 body

### 既有 agent 微调（不改代码）
只改 `agents/<name>.md` 的 body（system_prompt），运行时自动生效——优化 prompt、调整输出格式、加 guardrail 都不用改代码。

---

## 附：Agent 与阶段对照速查

| 想做什么 | 改哪 |
|---------|------|
| 换某 agent 模型 | `config/qa-loop.yaml` 的 `agent_models` |
| 调某 agent 方法论/prompt | `agents/<name>.md` body |
| 加新 agent | `.md` + runner + yaml（见第六章） |
| 加新测试数据源 | `agents/test-data-preparer.md` + yaml `test_data.data_sources` |
| 调 agent 工具权限 | `agents/<name>.md` frontmatter `tools` |
| 调 agent 在 loop 的位置 | `config/qa-loop.yaml` 的 `phases` |

---

*6 个 agent · 各配模型 · 最小权限 · 结构化通信 · 跨会话记忆 · 真实并行。*
