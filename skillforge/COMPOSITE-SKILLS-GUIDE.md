# 组合技能（Pipeline Skills）使用指南

> 把 7 个原子技能按**开发流程依赖**组合成 4 个流水线技能，**一个触发走完整条链**，减少手动切换成本。

---

## 核心理念：原子技能 vs 组合技能

| | 原子技能（7 个，已有） | 组合技能（4 个，新增） |
|---|---|---|
| **粒度** | 单一能力 | 多能力按流程编排 |
| **触发** | 单点需求 | 整条流程需求 |
| **关系** | 被组合技能引用 | 引用原子技能（不改它们） |
| **使用成本** | 需手动逐个调用 | 一个触发自动走完 |

**关键**：组合技能**不修改**原子技能，只是编排层——历史不动，原子技能仍可独立使用。

---

## 4 个组合技能一览

| 组合技能 | 流程依赖 | 覆盖原子技能 | 触发场景 |
|---------|---------|-------------|---------|
| **Pre-Merge Quality** | 审查→边界→安全 | Code Review + Edge Hunting + Security | 提交前 / 合并前检查 |
| **Test Pipeline** | 策略→单元→验收→集成→边界 | Test Strategy + Acceptance + Integration + Edge | 完整测试一个功能 |
| **Bug Resolution** | 定位→修复→审查→验证 | Bug Hunting + Code Review + Test Strategy | 端到端解决一个 bug |
| **Feature Release** | 审查→单元→验收→集成→边界→安全 | 全部 6 个（除了 Bug Hunting） | 新功能发布全流程 |

---

## 按开发阶段选用

```
需求 → 开发
        │
        ▼
   [新功能开发完成] ──→ Feature Release（全流程发布，最完整）
        │
        │ (只想轻量提交前检查)
        ├──→ Pre-Merge Quality（审查+边界+安全，3 阶段）
        │
        │ (专门做测试)
        ├──→ Test Pipeline（策略+单元+验收+集成+边界，5 阶段）
        │
        ▼
   上线
        │
        │ (出 bug 了)
        └──→ Bug Resolution（定位+修复+审查+验证，闭环）
```

### 选用决策

| 你现在的处境 | 用哪个组合 |
|-------------|-----------|
| 功能开发完，要发布 | **Feature Release**（最全） |
| 只想合并前快速质量门 | **Pre-Merge Quality**（轻量） |
| 要完整测试一个模块 | **Test Pipeline** |
| 线上出 bug 要彻底修 | **Bug Resolution** |

---

## 各组合技能详解

### 1. Pre-Merge Quality Pipeline（提交前质量门禁）

**流程**：Code Review → Edge Hunting → Security

**为什么这样排**：
1. 先 review 找出代码本身的问题（逻辑/正确性）
2. 再看 review 暴露的风险面有没有边界遗漏
3. 最后扫安全（注入/认证/数据）

**依赖关系**：review 的风险面 → 决定边界检查重点 → 决定安全扫描重点。findings 前向传递。

**门禁**：无 Critical + 无 High 安全问题 = 可合并。

**触发短语**："review before merge"、"pre-merge check"、"quality gate"、"ready to merge"

---

### 2. Test Pipeline（完整测试流水线）

**流程**：Test Strategy → 单元 → Acceptance → Integration → Edge Hunting

**为什么这样排**：
1. 先有策略（避免"想到哪测到哪"）
2. 单元是地基
3. 验收验证业务需求
4. 集成测服务接线
5. 边界加固收尾

**依赖关系**：策略的优先级矩阵 → 指导单元生成；单元的依赖图 → 指导集成；前面所有 → 指导边界查漏。

**门禁**：策略确认 + 单元覆盖达标 + 验收通过 + 集成绿 + 边界 P0 覆盖 = 完成。

**触发短语**："run full tests"、"complete testing"、"test pipeline"、"test this feature end-to-end"

---

### 3. Bug Resolution Pipeline（bug 解决闭环）

**流程**：Bug Hunting 定位 → 修复 → Code Review → Test Strategy 验证

**为什么这样排**：
1. 先定位根因（置信度≥80）
2. 最小根因修复（修所有 edge cases）
3. 审查修复有没有引入新问题
4. 验证 + 回归测试

**依赖关系**：根因 + edge cases → 指导修复；修复 diff → 指导审查；edge cases → 指导测试。

**闭环逻辑**：任一门禁失败 → 回到修复阶段重做。**上限 3 次迭代**防死循环。

**触发短语**："fix this bug completely"、"bug resolution"、"root cause and fix"、"end-to-end bug fix"

---

### 4. Feature Release Pipeline（功能发布全流程）

**流程**：Review → Unit → Acceptance → Integration → Edge → Security

**为什么这样排**：这是 Pre-Merge + Test Pipeline 的超集——一个功能从开发完到上线，必须过完整质量金字塔 + 安全。每阶段抓不同类问题，跳过任一都有生产事故风险。

**依赖关系**：review 的覆盖缺口 → 指导单元；业务需求 → 指导验收；外部依赖 → 指导集成；前面所有 → 指导边界；输入边界 → 指导安全。

**Go/No-Go**：全部门禁通过 = SHIP；任一失败 = HOLD。

**触发短语**："release a feature"、"ship this feature"、"go-live checklist"、"pre-release checks"

---

## 组合技能 vs 原子技能：什么时候用哪个

| 场景 | 用组合 | 用原子 |
|------|--------|--------|
| 端到端流程（发布/测试整个功能） | ✅ | |
| 单点需求（只查安全、只找根因） | | ✅ |
| CI/CD 自动化 | ✅（有清晰门禁） | |
| 快速 ad-hoc 检查 | | ✅（更轻量） |
| 团队标准化流程 | ✅（统一流程） | |
| 排查特定类型问题 | | ✅（精准） |

**原则**：流程性需求用组合，单点需求用原子。组合技能里每个阶段都引用原子技能——它们是互补的，不是替代。

---

## 团队落地建议

### 1. 纳入流程规范
把 4 个组合技能映射到团队的 SOP：
- PR 提交 → **Pre-Merge Quality**
- 新功能交付 → **Feature Release**
- 测试任务 → **Test Pipeline**
- Bug 工单 → **Bug Resolution**

### 2. CI/CD 自动化
组合技能有明确的**门禁条件**，适合 CI 自动判定：
```yaml
# PR 检查
- name: Pre-Merge Quality Gate
  run: skillforge run -p "pre-merge check on this PR" 

# 发布检查
- name: Feature Release Gate
  run: skillforge run -p "release feature: payment-refund"
```

### 3. 跨平台一致
组合技能的流程方法论跨工具通用：
- Claude Code：SKILL.md 自动发现
- Cursor：`.mdc` 规则（指导 AI 按流程走）
- Codex：`AGENTS.md` section（始终加载）

---

## 注意事项

1. **不修改原子技能**：组合技能是编排层，原子技能保持独立可用
2. **阶段顺序有依赖**：不要跳过前置阶段（如 Bug Resolution 跳过定位直接修 = 修症状）
3. **门禁失败要修后前进**：不要跳过失败的阶段
4. **N/A 阶段要标注**：小功能某些阶段可能不适用，明确记录（如"Stage 4 N/A：无外部依赖"）
5. **迭代有上限**：Bug Resolution 的闭环上限 3 次，防死循环
6. **独立使用原子技能依然有效**：组合技能只是减少手动切换，不是必需

---

## 完整技能清单（7 原子 + 4 组合 = 11 个）

### 原子技能（7）
Code Review Checklist · Test Strategy · Acceptance Testing · Integration Testing · Edge Case Hunting · Bug Hunting · Security Patterns

### 组合技能（4）
Pre-Merge Quality Pipeline · Test Pipeline · Bug Resolution Pipeline · Feature Release Pipeline

---

*组合技能把分散的能力按开发流程串成流水线——团队从"手动逐个调用"升级到"一个触发走完整条链"，显著降低使用成本。*
