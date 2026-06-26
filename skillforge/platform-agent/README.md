# 平台级 QA Loop 多 Agent 系统

> **⚠️ 早期变体 / legacy variant.** This is an earlier **4-stage** (Analyze → Review → Fix → Test) variant.
> The **canonical, tested, 6-stage** implementation lives at
> [`loop-engine/qa_loop.py`](../../loop-engine/qa_loop.py) (Scope → Review → Fix → TestData → Test → Confidence → Gate).
> New work should target `loop-engine/`; this directory is kept for reference and historical context.
> Do not assume the two `qa_loop.py` files stay in sync — they intentionally diverge (different stage counts).

> 一个**平台级通用 Agent**，以 loop 方式编排「审查 → 修复 → 测试」三个专业 Agent 并行/串行工作，直到质量门禁全部通过。
>
> 把 bug 修复、代码审查、测试三件事，封装成一个自动收敛的质量闭环。

---

## 架构

```
┌──────────────────────────────────────────────────────────┐
│              qa-orchestrator (编排者)                      │
│              平台级loop入口，调度子Agent                    │
│                                                          │
│   ┌──────────────────────────────────────────────┐        │
│   │              QUALITY LOOP                     │        │
│   │                                              │        │
│   │  [Analyze] → [Review] → [Fix] → [Test]       │        │
│   │                   │         │       │        │        │
│   │                   ▼         ▼       ▼        │        │
│   │              code-     bug-     test-         │        │
│   │              reviewer  fixer    runner        │        │
│   │                                              │        │
│   │  ←──── Gate Check ────┬──── pass? ──→ DONE   │        │
│   │                       │                      │        │
│   │                       no (loop back to Fix)   │        │
│   └──────────────────────────────────────────────┘        │
└──────────────────────────────────────────────────────────┘
```

## 组件

| 组件 | 文件 | 职责 |
|------|------|------|
| **qa-orchestrator** | `agents/qa-orchestrator.md` | 编排者，loop调度，门禁决策，升级 |
| **code-reviewer** | `agents/code-reviewer.md` | 扫描变更，返回高置信度 findings |
| **bug-fixer** | `agents/bug-fixer.md` | 接收 findings，应用根因修复 |
| **test-runner** | `agents/test-runner.md` | 跑测试 + 测覆盖率，返回结构化状态 |
| **QA Loop 引擎** | `qa_loop.py` | Python 编排引擎（质量门禁+收敛检测+升级） |
| **门禁配置** | `config/qa-loop.yaml` | 可配置的质量标准 |

## Loop 流程

```
Round N:
  [1] Review  → code-reviewer 找问题 (返回 findings)
  [2] Fix     → bug-fixer 修复 open findings (根因修复)
  [3] Test    → test-runner 跑测试 + 覆盖率
  [4] Gate    → 评估门禁:
                 ✗ 有 open Critical → continue (回到 Fix)
                 ✗ 测试失败 → continue (回到 Fix)
                 ✗ 覆盖率不足 → continue
                 ✓ 全部通过 → DONE (收敛)
```

## 质量门禁（可配置）

```yaml
gates:
  no_critical_issues: true     # 无 Critical issue
  tests_pass: true              # 测试全过
  coverage:
    line_pct_min: 80           # 行覆盖 ≥80%
    branch_pct_min: 70         # 分支覆盖 ≥70%
loop:
  max_iterations: 5            # 最多5轮防失控
```

## 使用方式

### 方式 1：作为 Agent（Claude Code 原生）

复制到 `.claude/agents/`，用户说"run QA loop"自动触发编排者：
```bash
cp -r platform-agent/agents/* .claude/agents/
```
然后：`"对 src/payment/ 跑 QA loop"`

### 方式 2：作为 Python 引擎（CI/CD 集成）

```python
import sys; sys.path.insert(0, "platform-agent")
from qa_loop import QALoop

qa = QALoop(config_path="platform-agent/config/qa-loop.yaml")
result = qa.run(change_scope="src/payment/", dry_run=False)  # dry_run=False 调用真实Agent
print(result.summary())
```

### 方式 3：CLI

```bash
python platform-agent/qa_loop.py src/payment/
```

## 关键设计

1. **编排者不干活**——orchestrator 只协调，修复/审查/测试全由专业 Agent 做（单一职责）
2. **收敛导向**——每轮 issue 应减少，不收敛则升级（不无限循环）
3. **结构化 Agent 间通信**——reviewer 返回 findings 列表 → fixer 接收并逐个修
4. **可配置门禁**——不同项目可设不同标准（关键系统可要求 90% 覆盖率）
5. **升级机制**——达到 max_iterations 或反复出现新 Critical 时，升级给用户决策

## 三个专业 Agent 的模型分层

| Agent | 模型 | 原因 |
|-------|------|------|
| code-reviewer | opus | 深度推理找问题 |
| bug-fixer | sonnet | 快速精准修复 |
| test-runner | sonnet | 执行+分析 |
| qa-orchestrator | opus | 调度决策需深度判断 |

## 与 7 个技能的关系

这 4 个 Agent **内置调用**前面的技能方法论：
- code-reviewer → 用 **Code Review Checklist** + **Security Patterns** 思想
- bug-fixer → 用 **Bug Hunting** 根因分析
- test-runner → 用 **Test Strategy** 覆盖率目标 + **Integration Testing** / **Acceptance Testing**

技能是「知识」，Agent 是「执行者」，Loop 是「编排」——三层组合成完整的平台级能力。
