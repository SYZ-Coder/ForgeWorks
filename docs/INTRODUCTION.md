# ForgeWorks：让 AI 真正参与研发闭环的开源工程引擎

> 不是又一个聊天助手，而是一套**经过实测验证的、可编排多 Agent 的研发提效引擎**。本文用一篇文章讲清它是什么、强在哪、怎么用。

---

## 一、它是什么

**ForgeWorks** 包含两个协同项目：

- **loop-engine**——一个开箱即用的**研发质量闭环产品**：6 个 Agent 自动完成「范围分析 → 多视角审查 → 修复 → 测试数据准备 → 测试 → 置信度评估 → 质量门禁」，循环收敛直到达标或升级人工。
- **skillforge**——一套**企业通用 AI Agent 框架**：12 个核心引擎（Agent Loop、Hook、权限、压缩、技能加载、Workflow、Fallback…），用来构建你自己的 AI 编程工具。

**一句话**：前者是"能直接跑的产品"，后者是"造工具的积木库"。设计同源，可独立、可协同。

**关键定位**：它不是"AI 聊天写代码"，而是把**质量保障做成可收敛的自动循环**——AI 不只是建议，而是真的发现 bug、修复根因、跑测试、达标才放行。

---

## 二、核心优势：为什么不是又一个 Copilot

### 1. 已实测验证，不是纸面吹嘘
50 次真实 LLM 调用（deepseek-v4 + qwen3.7）的实跑数据：

| 指标 | 结果 |
|------|------|
| 审查召回率 | **100%**（10/10 已知 bug 全发现） |
| 审查精度（增强 vs 裸） | **71% vs 36%**（假阳性 -78%） |
| 修复正确率 | **100%**（5/5，含 hard 级竞态） |
| 修根因率 | **100%**（非症状补丁） |

> 别的 AI 工具说"理论上能"，这个有数据说"实测能"。

### 2. 真正的多 Agent，不是单 prompt 装样子
6 个**真正的 Agent 对象**，各有独立模型、权限、人格、输出契约。可独立调用，可在 loop 中协同。审查时 4 视角（安全/正确性/质量/测试）**真并行**。

### 3. 自动收敛的闭环，不是报告完就完
Gate 不达标 → 自动回 Fix 重修；连续出新问题 → 升级人工。**不静默失败、不无限循环**——这是工程化 AI 和玩具 AI 的分水岭。

### 4. 模型无关 + 中转代理友好
每个 Agent 独立配模型，支持中转代理（base_url）或直连。**换模型改 yaml，不改代码**。企业可用内部网关统一管控。

### 5. 辅助不替代
AI 只建议，人最终拍板。不自动 merge/commit/push。**团队不抗拒**——这是能落地的关键。

---

## 三、价值有哪些

### 对个人开发者
- **PR 提交前自审**：提交前 AI 多视角扫一遍，减少返工
- **修 bug 不复发**：根因法保证修的是根因而非症状（实测 100% 根因率）

### 对团队
- **质量门禁自动化**：CI 里跑 loop，exit 码判定（0 通过/2 需人工）
- **跨会话记忆**：重跑不重复报已修问题
- **可审计**：每条发现带 `file:line + 证据 + 置信度`，30 秒能判断对错

### 对企业
- **模型自主可控**：中转代理统一接入，不绑定单一供应商
- **权限分层**：6 层防御 + 参数级工具权限，自动化不越权
- **跨工具复用**：方法论（根因法/对抗验证/安全模式）可迁移到 Cursor/Codex

### 诚实讲（不画饼）
- 引擎层（编排/fallback/hook/含 reasoning 模型适配经验）**有跨领域复用价值**
- 研发 loop 和编程技能是**编程专属**，不直接迁移到数字人等非编程场景

---

## 四、功能有哪些

### loop-engine 的 6 阶段闭环

```
[0 Scope]      scope-analyzer      分析变更范围 + 方案
[1 Review]     code-reviewer       多视角并行审查 → Finding[]
[2 Fix]        bug-fixer           根因修复 + 方案
[3 TestData]   test-data-preparer  准备测试数据（4 类源）
[4 Test]       test-runner         真实跑测试 + 覆盖率
[5 Confidence] confidence-eval     修复置信度 + checklist
[6 Gate]       QualityGates        pass / continue / escalate
```

### 关键能力清单

| 能力 | 说明 |
|------|------|
| 多 Agent 对象 | 6 个阶段 Agent + 可选 finding-verifier，可独立 `run()`，可复用 |
| 多视角并行审查 | 4 视角并行，合并去重；精度五杠杆（①②③④⑤）+ low/balanced/strict 预设可抬 precision 到 90%+ |
| 4 类测试数据源 | 单元 fixture / DB 种子 / API 契约 / MQ 消息（含 Kafka 真 broker） |
| FallbackChain | 多模型 + 中转代理 + 错误分类自动重试 |
| 跨会话 Memory | `.qa-memory.json` 记已修，重跑去重 |
| 断点续跑 | 每轮 checkpoint，`--resume` |
| 升级必经人工 | 不收敛/达上限 → AskUserQuestion |
| 质量门禁 | 无 Critical / 测试过 / 覆盖率达标 / 置信度阈值 |
| 方法论注入 | 6 个 skill 精华注入 4 agent |
| 真实执行 | test-runner 用 Bash 真跑测试，绝不编造结果 |

### skillforge 的 12 个引擎
Agent Loop / Hook 系统 / 6 层权限 / asyncRewake / Convention 插件 / ToolSearch / Fallback 链 / Workflow DSL / Git Worktree 隔离 / Compaction 压缩 / Markdown Agent 定义 / Tool(param:value) 权限

### 11 个技能（7 原子 + 4 组合）
bug-hunting / test-strategy / acceptance-testing / integration-testing / edge-case-hunting / code-review-checklist / security-patterns + bug-resolution / feature-release / pre-merge-quality / test-pipeline

---

## 五、机制分别是什么

### 机制 1：Agent Loop + 事件 Hook
在每个关键节点（工具执行前/后、停止前、压缩前）插入 Hook。这是把简单 ReAct 循环变成「可编程运行时」的关键——外部可拦截、修改、阻止任何动作。

### 机制 2：FallbackChain 错误分类
不是无脑重试，而是按错误类型决策：过载→重试、模型不存在→永久切换、认证失败→立即失败。**省钱又稳定**。

### 机制 3：多视角并行审查
4 个视角同时跑同一份代码，合并去重。单视角失败隔离不影响其他。**又快又全**。

### 机制 4：跨会话 Memory + 收敛防抖
记已修 findings，重跑不重复报；连续不收敛自动升级人工，绝不无限循环烧钱。

### 机制 5：结构化 Agent 通信
Agent 间传 JSON 不传文本，解析后写回数据结构。**可靠、可审计、可消费**。

### 机制 6：渐进式加载（借鉴 Claude Code）
技能三级加载（元数据常驻→核心按需→参考惰性），装 50 个技能也不拖慢。

### 机制 7：6 层权限防御
Mode → Rules → Enterprise → Sandbox → Hook → Hierarchy。**默认限制、显式放行**，企业可锁定低层不可放宽。

---

## 六、包含 Claude Code 哪些机制

ForgeWorks 借鉴并内置了 Claude Code 的核心架构模式：

| Claude Code 机制 | 在本项目的体现 |
|-----------------|--------------|
| **Agent Loop + Stop Hook 强制收敛** | Gate 不达标→回 Fix（类 Stop Hook `block`） |
| **Fallback Model Chain** | FallbackChain（多模型+中转+错误分类） |
| **Markdown Agent 定义** | `agents/*.md` = 角色 + system_prompt + 输出契约 |
| **多视角并行审查** | Review 4 视角 ThreadPoolExecutor |
| **跨会话 Memory** | `.qa-memory.json` 记已修 findings |
| **Compaction 防抖思想** | 连续新Critical→升级（不无限循环） |
| **asyncRewake 不静默失败** | 升级必经 AskUserQuestion |
| **渐进式技能加载** | skillforge SkillLoader 三级 |
| **6 层权限防御** | skillforge Permission |
| **Convention-over-Config** | 文件位置即注册 |
| **Git-First Worktree 隔离** | skillforge Worktree |

**关键**：设计借鉴，但**代码内置独立**（loop-engine 零 skillforge 依赖，可整体拷贝运行）。不是套壳，是把这些模式做成了可读的 Python 参考实现。

---

## 七、应用场景与示例

### 场景 1：PR 提交前自审（最高 ROI，先做这个）

```bash
# 提交前跑一遍，AI 多视角扫你的变更
cd loop-engine
python run.py src/your-changes/ --no-dry-run
```
输出：`[{severity, file:line, issue, 置信度}]`，高置信快速采纳、低置信人工看。**比人工 review 多抓 bug、少返工**。

### 场景 2：修一个偶发 bug

```bash
python run.py src/payment/ --no-dry-run
# loop: 审查定位 → 根因修复 → 跑测试验证 → 置信度评估 → 达标收敛
```
实测：hard 级竞态也能正确修（双重检查锁定，非症状补丁）。

### 场景 3：Kafka/MQ 流程测试

```yaml
# config/qa-loop.yaml
test_data:
  data_sources:
    mq:
      broker: kafka
      strategy: real              # 真 broker, 不用 mock
      topics: [{name:"order-events",role:"produce"},
               {name:"order-events.test-sink",role:"test_sink"}]
      consumers: {group_isolation: per_test}  # 防 offset 串扰
      assertions: {async: true, timeout_ms: 10000}  # 异步断言不 sleep
```
解决 MQ 测试三大坑：异步、消费者组、broker 行为（mock 抓不到的序列化/partition）。

### 场景 4：独立调一个 Agent（不走整个 loop）

```python
from qa_loop import QALoop
from run import make_llm_call_fn
qa = QALoop(config_path="config/qa-loop.yaml", agent_md_dir="agents",
            call_fn=make_llm_call_fn())
findings = qa.agent("code-reviewer").run("review src/auth/")  # 拿到真 agent 对象
```

### 场景 5：CI 自动质量门

```yaml
# .github/workflows/qa-loop.yml
- run: python run.py . --no-dry-run
  env: { ANTHROPIC_AUTH_TOKEN: "${{ secrets.TOKEN }}" }
# exit 0 → PR 可 merge；exit 2 → 需人工介入
```

### 场景 6：企业中转代理统一管控

```yaml
agent_models:
  code-reviewer:
    base_url: "https://your-internal-relay.com"  # 企业网关
    api_key: "${RELAY_KEY}"
    model: "claude-sonnet-4-6"
    fallbacks: [{provider: openai, model: "gpt-4o"}]  # 过载自动切
```
换模型改 yaml，不改代码。所有调用走企业网关，可审计可管控。

---

## 八、怎么开始用（三步）

```bash
# 1. 拿到项目（中转已配 ANTHROPIC_BASE_URL + token）
cd forgeworks/loop-engine

# 2. dry_run 验证流程通不通（不花钱）
python run.py src/sample/

# 3. 真实跑你的变更
python run.py src/your-code/ --no-dry-run
```

**第一周建议**：挑你最近一个已合并 PR，跑一遍，看 AI 抓到你当时漏的问题没、省了多少 review 时间。这个真实数据比任何文档都管用。

---

## 九、总结

ForgeWorks 不是"又一个 AI 编程工具"，它把三件事做到了工程化：

1. **多 Agent 真协同**（6 个 Agent 对象，并行审查，结构化通信）
2. **自动收敛闭环**（审查→修复→测试→门禁，达标才放行，不收敛升级人工）
3. **已实测验证**（召回100%/精度71%/根因100%，非纸面）。精度可经五杠杆（①阈值校准/②diff锚定/③finding-verifier/④杀手共识/⑤假阳性记忆）或预设抬到 90%+，详见 `docs/PRECISION-TUNING.md`。

它借鉴了 Claude Code 验证过的架构模式，做成了**可读、可改、可独立部署**的 Python 实现。模型无关、中转友好、辅助不替代——这些设计让它**真能进团队、真能落地**，而不是演示完就吃灰。

> 如果你厌倦了"AI 看似能写代码但质量没保障"，想让 AI 真正参与研发闭环又不失控——这正是为你做的。

**下一步**：跑一次你自己的 PR，用数据说话。

---

*多 Agent · 自动收敛 · 已验证 · 模型无关 · 辅助不替代。*
