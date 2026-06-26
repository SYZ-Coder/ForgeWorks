# 平台级 Agent：端到端使用指南

> QA Loop 多 Agent 系统的**跨平台适配** + **真实 LLM 接入**两份完整示例。

---

## 第一部分：跨平台适配（Cursor / Codex / Claude Code）

### 三家能力差异（诚实说明）

平台级 Loop 的「并行多 Agent 编排」能力，三家有**本质差异**：

| 能力 | Claude Code | Cursor | Codex CLI |
|------|-------------|--------|-----------|
| **真·并行子 Agent** | ✅ 原生 spawn | ❌ 单 Agent 顺序 | ❌ 单 Agent 顺序 |
| **结构化 Agent 间通信** | ✅ findings 传递 | ⚠️ 自产自销 | ⚠️ 自产自销 |
| **强制质量门禁** | ✅ Python 引擎 | ⚠️ 靠 AI 自觉 | ⚠️ 靠 AI 自觉 |
| **防失控上限** | ✅ max_iterations | ⚠️ 自觉 | ⚠️ 自觉 |

**结论**：只有 Claude Code 能真正实现「并行多 Agent + 强制门禁」。Cursor/Codex 是「单 AI 按 loop 协议执行」。

### 安装步骤

**Claude Code**（最强，真并行）：
```bash
cp platform-agent/agents/*.md .claude/agents/
# 用法: 对话中说 "对 src/payment/ 跑 QA loop"
```

**Cursor**（适配版，单 Agent 执行 loop 协议）：
```bash
mkdir -p .cursor/rules
cp cross-platform/cursor/rules/qa-loop.mdc .cursor/rules/
# 编辑源码时自动按 loop 协议工作
```

**Codex**（适配版，总加载）：
```bash
# 把 AGENTS.md 的 QA Loop section 合并进你项目的 AGENTS.md
# Codex 启动时自动加载，按协议执行
```

详见 [cross-platform/PLATFORM-AGENT-GUIDE.md](../cross-platform/PLATFORM-AGENT-GUIDE.md)

---

## 第二部分：真实 LLM 接入端到端示例

### 示例文件
[platform-agent/examples/real_llm_run.py](examples/real_llm_run.py)

### 三种运行模式

```bash
cd skillforge

# 模式1: mock（默认，无需API key，演示loop收敛）
python platform-agent/examples/real_llm_run.py --mode mock --scope src/pay.py

# 模式2: real（需 Anthropic API key）
export ANTHROPIC_API_KEY=sk-ant-xxx
python platform-agent/examples/real_llm_run.py --mode real --scope src/payment/

# 模式3: openai（需 OpenAI API key）
export OPENAI_API_KEY=sk-xxx
python platform-agent/examples/real_llm_run.py --mode openai --scope src/api/
```

无 key 时 `--mode real` 会**自动回退到 mock**，不会报错。

### 示例做了什么

1. **加载 4 个 Agent 的 .md 定义** → 提取每个的 system_prompt（Markdown body）
2. **构造 LLM 调用器**：mock/anthropic/openai 三种 Provider 统一接口
3. **真实 Agent Runner**：
   - `run_reviewer`: 读 `git diff` 作为上下文 → 调 LLM（opus）→ 解析 findings JSON
   - `run_fixer`: 把 findings 给 LLM（sonnet）→ 返回修复方案
   - `run_tester`: **真实执行测试命令**（subprocess，非 LLM 编造）→ LLM 分析结果
4. **注入 QALoop**：用真实 runner 替换 mock，跑收敛 loop

### 关键设计点

**真实测试执行**（不靠 LLM 编造测试结果）：
```python
def _execute_tests(self, scope):
    # 自动检测项目类型并真实跑测试
    for cmd, check in [
        (["npm", "test"], "package.json"),
        (["python", "-m", "pytest"], "pytest.ini"),
        (["go", "test", "./..."], "go.mod"),
    ]:
        ...
```

**结构化 Agent 间通信**：
```
reviewer → [{severity, file:line, category, issue, fix_hint}, ...]
              ↓
fixer    → [{file, status, summary}, ...]
              ↓
test-runner → {tests: {total, passed, failed}, coverage: {line_pct, branch_pct}}
```

**JSON 容错解析**：LLM 可能返回带 markdown 围栏或多余文本，`_extract_json` 自动剥离。

### 验证结果（mock 模式）

```
Round 1:
  [1/3] Code Review...     Found 2 new issues (1 critical)
  [2/3] Bug Fix...         Fixed 2
  [3/3] Test Run...        Tests: 10/10, Coverage: 87% line / 74% branch
  ✓ GATES PASSED

QA Loop Complete
  Iterations: 1
  Converged: Yes
  Final open issues: 0
```

1 轮收敛——展示成功路径。

### 接入真实 LLM 的步骤

1. 安装 SDK：
   ```bash
   pip install anthropic   # 或 pip install openai
   ```

2. 设置 key：
   ```bash
   export ANTHROPIC_API_KEY=sk-ant-xxx
   ```

3. 运行：
   ```bash
   python platform-agent/examples/real_llm_run.py --mode real --scope src/payment/
   ```

4. 真实模式下：
   - reviewer 用 opus 深度审查 git diff
   - fixer 用 sonnet 给修复方案
   - tester 真实跑你的测试 + LLM 分析覆盖率
   - loop 根据真实质量门禁收敛

### 模型分层（已内置）

| Agent | 模型 | 原因 |
|-------|------|------|
| code-reviewer | opus | 深度推理找问题 |
| qa-orchestrator | opus | 调度决策 |
| bug-fixer | sonnet | 快速精准修复 |
| test-runner | sonnet | 执行+分析 |

---

## 完整文件清单

```
platform-agent/
├── agents/                          # 4个Agent定义(Claude Code用)
│   ├── qa-orchestrator.md
│   ├── code-reviewer.md
│   ├── bug-fixer.md
│   └── test-runner.md
├── qa_loop.py                       # Loop编排引擎
├── config/qa-loop.yaml              # 质量门禁配置
├── examples/
│   └── real_llm_run.py              # 真实LLM接入示例(本文件)
└── README.md

cross-platform/
├── cursor/rules/qa-loop.mdc         # Cursor适配
├── codex/AGENTS.md                  # Codex适配(含QA Loop section)
└── PLATFORM-AGENT-GUIDE.md          # 三家能力对照
```

---

## 推荐使用路径

| 你的场景 | 用什么 |
|---------|--------|
| 要**真并行+强制门禁**（CI/CD自动化） | Claude Code + `qa_loop.py` + `real_llm_run.py --mode real` |
| **日常 Cursor** 开发要 QA 指导 | Cursor `.mdc` |
| **Codex CLI** 工作流 | `AGENTS.md` QA Loop section |
| **快速演示**理解 loop 机制 | `python real_llm_run.py --mode mock` |
| **集成到自己系统** | 参考 `real_llm_run.py` 的 `RealAgentRunner` |

---

*平台级 Agent 把「审查→修复→测试」封装成一个自动收敛的质量闭环，跨三家工具通用，真实 LLM 可接入。*
