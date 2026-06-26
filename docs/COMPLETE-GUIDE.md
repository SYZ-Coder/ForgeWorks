# ForgeWorks 完整能力总集

> ForgeWorks 框架下两个子项目（SkillForge 技能库框架 + LoopEngine 循环引擎）的**功能、价值、运行机制、应用场景、落地推行**一站式总集。
>
> 已验证（真实 LLM 实跑：召回100%/精度71%/根因100%）。本文是查阅入口，细节见各子文档。

---

## 目录

- [一、两个项目是什么](#一两个项目是什么)
- [二、完整功能清单](#二完整功能清单)
- [三、价值评估（已验证）](#三价值评估已验证)
- [四、运行机制详解](#四运行机制详解)
- [五、如何应用——场景映射](#五如何应用场景映射)
- [六、如何落地——团队推行](#六如何落地团队推行)
- [七、快速介入（明天就能做）](#七快速介入明天就能做)
- [八、文档导航](#八文档导航)

---

## 一、两个项目是什么

| | skillforge | loop-engine |
|---|---|---|
| **定位** | 通用框架/引擎库 | 研发闭环产品 |
| **是什么** | 造 AI 编程工具的积木库 | 开箱即用的质量闭环 |
| **粒度** | 12 引擎 + SDK + CLI + 插件 + 11 技能 | 6 阶段 loop + 6 agent（+ 可选 finding-verifier） |
| **用途** | 构建自己的 AI Agent 系统 | 直接跑 PR审查/bug修复/测试 |
| **依赖** | 零外部依赖 | 自包含（零 skillforge 依赖） |

**一句话**：skillforge = 积木库（造工具）；loop-engine = 开箱即用产品（跑研发闭环）。设计同源、可协同。

---

## 二、完整功能清单

### loop-engine（产品，直接用）

**6 阶段研发闭环**：
```
[0 Scope]→[1 Review]→[2 Fix]→[3 TestData]→[4 Test]→[5 Confidence]→[6 Gate]
```

| 能力 | 说明 |
|------|------|
| 6 个真 Agent 对象 | scope-analyzer/code-reviewer/bug-fixer/test-data-preparer/test-runner/confidence-evaluator，可独立 run |
| 多视角并行审查 | Review 4 视角（correctness/security/quality/tests）并行 |
| 4 类测试数据源 | unit fixtures / DB 种子 / API 契约 / MQ 消息（含 Kafka 真 broker） |
| FallbackChain 模型层 | 每 agent 独立模型 + 中转代理/直连 + 错误分类重试 |
| 跨会话 Memory | `.qa-memory.json` 记已修 findings，重跑不重复报 |
| 断点续跑 | 每轮 checkpoint，`--resume` 续跑 |
| 升级必经人工 | 不收敛/达上限/连续新Critical → AskUserQuestion |
| 质量门禁 | 无Critical/测试过/覆盖率达标/置信度阈值 |
| 真实执行 | test-runner 用 Bash 真跑测试，不编造结果 |
| 方法论注入 | 6 个 skill 精华注入 4 agent（对抗验证/根因法/9安全模式等） |
| 协同① WorkflowEngine | Review 接 skillforge（并行+budget+structuredOutput） |
| 协同② HookSystem | PostToolUse 异步审查 + Stop hook 强制继续 |

### skillforge（框架，造工具用）

**12 个核心引擎**：
| 引擎 | 作用 |
|------|------|
| Agent Loop + Hook | ReAct 循环每个节点插事件 |
| 渐进式技能加载 | 三级（元数据→核心→参考），2% 预算 |
| 6 层权限防御 | Mode→Rules→Enterprise→Sandbox→Hook→Hierarchy |
| asyncRewake | PostToolUse 异步审查后重新唤醒 |
| Convention-over-Config | 文件位置即注册 |
| ToolSearch | 工具超 10% 预算延迟加载 |
| Fallback Model Chain | 多模型按序 fallback |
| Workflow DSL | agent/parallel/pipeline/phase 编排 |
| Git-First 隔离 | Worktree 作 Agent 边界 |
| Compaction | 上下文超限压缩+防抖 |
| Markdown Agent 定义 | .md+frontmatter 声明 Agent |
| Tool(param:value) | 参数级权限匹配 |

**11 个技能**（7 原子 + 4 组合）：bug-hunting / test-strategy / acceptance-testing / integration-testing / edge-case-hunting / code-review-checklist / security-patterns + bug-resolution / feature-release / pre-merge-quality / test-pipeline

---

## 三、价值评估（已验证）

> 不是纸面评估，是 50 次真实 LLM 调用（deepseek-v4 + qwen3.7）实跑数据。见 [experiment/RESULT-REPORT.md](loop-engine/experiment/RESULT-REPORT.md)。

### 实测结果

| 维度 | 结果 | 决策门 | 判定 |
|------|------|--------|------|
| 审查召回率 | 100% (10/10) | ≥70% | ✅ |
| 审查精度（增强 vs 裸） | 71% vs 36%（假阳性 -78%） | ≤30% | ✅ |
| 修复正确率 | 100% (5/5) | ≥70% | ✅ |
| 修根因率 | 100% (5/5) | — | ✅ 超预期 |

> 71% 是 baseline（recall-first，精度杠杆默认关）。五杠杆（①阈值校准/②diff锚定/③finding-verifier/④杀手共识/⑤假阳性记忆）或 `review.precision_preset: low/balanced/strict` 可抬到 90%+。实测脚本 `experiment/calibrate_threshold.py` + `experiment/run_precision_ablation.py`。详见 `docs/PRECISION-TUNING.md`。

### 价值分层

| 层 | 价值 | 真实度 |
|----|------|--------|
| **方法论层**（根因法/对抗验证/置信度/边界/安全模式） | 实测有效（精度+35pp） | 高 ✅ |
| **架构参考层**（loop收敛/fallback/Hook/结构化通信） | Claude Code 已验证 | 高 ✅ |
| **自动化闭环层**（PR审查→修复→测试） | 实测能正确修复（含hard级竞态） | 中高 ✅ |
| **工程经验层**（reasoning模型适配/判定口径） | 实验暴露已沉淀 | 高 ✅ |

### 对企业数字人平台（诚实讲）
- **引擎层**（agent编排/fallback/hook/含reasoning适配经验）→ 有沉淀复用价值
- **应用层**（研发loop/编程skills）→ 编程专属，不直接迁移数字人

---

## 四、运行机制详解

### 4.1 两种执行模式
- **dry_run**（默认）：顺序 mock，验证编排逻辑（不调模型）
- **真实运行**（`--no-dry-run`）：多 agent + Review 4 视角并行

### 4.2 单轮时序
```
[0 Scope] 首轮: scope-analyzer → 范围+方案
[1 Review] 真实时: correctness/security/quality/tests 4视角【并行】→ 去重 Finding[]
[2 Fix]    bug-fixer 逐条修复 → 写回 solution/status
[3 TestData] test-data-preparer → 4类数据源报告
[4 Test]    test-runner 真实执行 → TestStatus(覆盖率)
[5 Confidence] confidence-evaluator → 置信度+证据+checklist
[6 Gate]    QualityGates → pass/continue(回Fix)/escalate(AskUser)
```

### 4.3 多视角并行
```
ThreadPoolExecutor(4): correctness + security + quality + tests 同时跑
合并去重(file:issue) → Finding[]
单视角失败隔离（返回[]，不影响其他）
```

### 4.4 Agent 间数据流（结构化通信）
```
scope-analyzer   → {scope_report, change_plan}
code-reviewer    → [{Finding}] JSON
bug-fixer        → [{key,file,status,solution}] → 写回 Finding
test-data-preparer → {sources,coverage,risks} → TestDataReport
test-runner      → {total,passed,coverage} → TestStatus
confidence-eval  → [{confidence,evidence}] → 写回 Finding
```

### 4.5 FallbackChain 错误分类
```
过载(529)/不可用(503) → 重试1次在 fallback
模型不存在(404)        → 永久切换到 fallback
认证(401)/限流(429)/超大/网络 → 立即失败
```

### 4.6 收敛防抖
- 去重（本轮 + 跨会话 memory）+ max_iterations + 升级阈值

### 4.7 上下文管理（三大机制，借鉴 Claude Code）
| 机制 | 作用 | 在 loop 的状态 |
|------|------|--------------|
| **Memory** | 跨会话记已修 findings | ✅ 已落地（`.qa-memory.json`） |
| **Compaction** | 长历史压缩 | ⚠️ 边际低（loop调用独立不累积） |
| **Skill渐进加载** | 三级按需加载 | ⚠️ 部分借鉴（loop用静态注入，纯SDK无Skill工具） |

> 详见 [DEEP-MECHANISM-COMPACTION-MEMORY-SKILL.md](skillforge/DEEP-MECHANISM-COMPACTION-MEMORY-SKILL.md)

### 4.8 协同（loop ↔ skillforge）
- **协同①**：Review 接 WorkflowEngine（并行+budget+structuredOutput），不可见时静默回退
- **协同②**：接入 HookSystem（PostToolUse 异步审查 + Stop 强制继续），无配置时回退

---

## 五、如何应用——场景映射

| 场景 | 用什么 | 介入点 | 接受度 |
|------|--------|--------|--------|
| **PR 提交前自审** ⭐ | code-reviewer 单 agent | 提交前 | 高（纯辅助零风险） |
| **修一个 bug** | bug-fixer + test | 修复时 | 中高 |
| **新功能集成测试** | test-data + test-runner | 测试阶段 | 中 |
| **Kafka/MQ 流程测试** | + mq 配置 | 集成测试 | 中 |
| **强制置信度** | confidence 门禁 | 关键系统 | 中 |
| **关键系统提标准线** | project_overrides | — | 中 |
| **CI 自动化质量门** | 完整 loop --no-dry-run | CI | 中（积累后） |
| **生产关键路径** | 完整 loop | **暂缓** | 低（信任足够后） |

### 决策树
```
开始任务
├─ PR审查？→ code-reviewer 单 agent（先这个）
├─ 修bug？→ bug-fixer 闭环
├─ 新功能测试？→ test-data + test-runner
└─ CI门禁？→ 完整 loop
```

---

## 六、如何落地——团队推行

### 核心策略：单点切入 + 辅助不替代 + 数据破冰

| 团队顾虑 | 破法（用实跑数据） |
|---------|------------------|
| "AI不准" | 召回100%、精度71%（比裸审高35pp） |
| "假阳性烦" | 增强后4/14（-78%），每条带置信度 |
| "怕改坏代码" | 只建议不改，merge人来，reviewer只读 |
| "配置复杂" | 中转已就绪，一键命令，成员不用懂agent |

### 4 周渐进路径
```
第0周  Champion破冰（1人跑5个真实PR出数据）
第1-2周 单点PR自审（自愿，辅助定位）
第3-4周 bug闭环（受限范围，建议人采纳）
第5周+  评估→达标扩全团队，不达标调优再试
```

### 推广决策门
- PR自审返工率降 ≥30%
- 假阳性干扰 <30%
- 自愿使用率 >50%

### 5 个接受原则
1. 辅助不替代（不自动 merge/commit/push）
2. 不强制（自愿用，省时间者自然扩散）
3. 范围先非核心
4. 透明可审计（每条带 file:line + 证据 + 置信度）
5. 有 Champion 带头

> 详见 [ADOPTION-GUIDE.md](loop-engine/ADOPTION-GUIDE.md)

---

## 七、快速介入（明天就能做）

### Champion 第一周动作
1. 复制项目到工作机（中转已配 `ANTHROPIC_BASE_URL` + token）
2. 挑你最近一个 PR（已合并、有已知问题最好）
3. 跑：`python run.py <你的变更目录> --no-dry-run`
4. 记录：报多少 finding、命中几个真问题、假阳性几个、省多少时间
5. 对比：和当时人工 review 比——loop 抓到你漏的吗？
6. 反馈：把数据给团队看

### 命令速查
```bash
cd loop-engine

# dry_run（无需key，验证流程）
python run.py src/changed/

# 真实运行（中转已配）
python run.py src/changed/ --no-dry-run

# 断点续跑
python run.py src/changed/ --resume
```

退出码：`0` 收敛 / `1` 未通过 / `2` 升级人工

### 独立调某个 agent（不走整个 loop）
```python
from qa_loop import QALoop
from run import make_llm_call_fn
qa = QALoop(config_path="config/qa-loop.yaml", agent_md_dir="agents",
            call_fn=make_llm_call_fn())
findings = qa.agent("code-reviewer").run("review src/x")  # 真正的agent对象
```

---

## 八、文档导航

### 主入口（先看这些）
| 文档 | 内容 |
|------|------|
| **本文（COMPLETE-GUIDE.md）** | 一站式总集 |
| [loop-engine/OVERVIEW.md](loop-engine/OVERVIEW.md) | loop 一页纸总览 |
| [loop-engine/USER-GUIDE.md](loop-engine/USER-GUIDE.md) | 使用 + 核心运行机制 |
| [loop-engine/ADOPTION-GUIDE.md](loop-engine/ADOPTION-GUIDE.md) | 团队落地推行 |

### 深入（按需查）
| 文档 | 内容 |
|------|------|
| [loop-engine/AGENTS-GUIDE.md](loop-engine/AGENTS-GUIDE.md) | 6 agent 职责/配置/扩展 |
| [loop-engine/AGENT-ENHANCEMENTS.md](loop-engine/AGENT-ENHANCEMENTS.md) | 方法论注入详解 |
| [loop-engine/experiment/RESULT-REPORT.md](loop-engine/experiment/RESULT-REPORT.md) | 验证实验报告（实跑数据） |
| [skillforge/DEEP-MECHANISM-COMPACTION-MEMORY-SKILL.md](skillforge/DEEP-MECHANISM-COMPACTION-MEMORY-SKILL.md) | 三大机制深度实现 |
| [skillforge/CAPABILITIES-MAPPING.md](skillforge/CAPABILITIES-MAPPING.md) | 能力溯源与团队指南 |
| [skillforge/CLAUDE-CODE-FEATURES.md](skillforge/CLAUDE-CODE-FEATURES.md) | Claude Code 用户功能 |

### 协同与扩展
| 文档 | 内容 |
|------|------|
| [README.md](README.md) | ForgeWorks 统一管理 + 协同说明 |
| [skillforge/cross-platform/CROSS-PLATFORM-GUIDE.md](skillforge/cross-platform/CROSS-PLATFORM-GUIDE.md) | Cursor/Codex 适配 |
| [skillforge/SKILLS-OVERVIEW.md](skillforge/SKILLS-OVERVIEW.md) | 11 技能功能说明 |

---

## 附录：完整项目结构

```
forgeworks/
├── README.md                      # 统一管理入口 + 协同
├── COMPLETE-GUIDE.md              # 本文（一站式总集）
│
├── loop-engine/              # 产品（开箱即用）
│   ├── qa_loop.py / fallback_chain.py / run.py
│   ├── config/qa-loop.yaml        # 全配置（含 MQ/置信度/checkpoint）
│   ├── agents/ (6个.md)
│   ├── experiment/                # 验证实验（实跑数据）
│   └── 6 份文档（README/OVERVIEW/USER-GUIDE/AGENTS-GUIDE/AGENT-ENHANCEMENTS/ADOPTION-GUIDE）
│
└── skillforge/                    # 框架（造工具）
    ├── src/core (12引擎) + sdk + cli
    ├── skills/ (11技能)
    ├── plugins/ + config/ + examples/
    └── 10+ 份文档
```

---

*功能 · 价值 · 机制 · 应用 · 落地 · 场景，一站式完整总集。已验证有效，单点切入，辅助不替代，数据破冰。*
