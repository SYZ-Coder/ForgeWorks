# Claude Code 适配（零改动，原生支持）

这 19 个技能**本身就是按 Claude Code 的 SKILL.md 规范设计的**，无需任何修改，直接复制即可使用。覆盖完整 SDLC：需求 → 设计 → 开发 → 审核 → 测试 → bug 修复 → 回归 → 上线 → 复盘。

## 19 个技能清单

### 一、7 个原子测试/质量技能
1. Code Review Checklist — 代码审核（对抗式验证，只报≥80置信度）
2. Test Strategy — 测试策略（先规划再写，P0-P3 优先级）
3. Acceptance Testing — 验收测试（BDD/Gherkin，业务驱动）
4. Integration Testing — 集成测试（依赖策略+契约测试）
5. Edge Case Hunting — 边界猎杀（5 类边界）
6. Bug Hunting — bug 追踪（复现→追踪→根因→修→验）
7. Security Patterns — 安全审查（9 模式预筛+25+ OWASP 类）

### 二、6 个生命周期扩展技能
8. Requirement Analysis — 需求分析（INVEST+验收标准前置+DoD）
9. Design & API Design — 设计/接口设计（契约优先+ADR+对抗式评审）
10. Implementation Guide — 开发实现（TDD 红绿重构+契约驱动+小步提交）
11. Regression Acceptance — 回归验收（三轴验证+真回归vs旧断言区分）
12. Release Ops — 发布运维（灰度+回滚预案+golden signals+移动端附录）
13. Change Impact Analysis — 变更影响分析（爆炸半径追踪，支持 `--depth 2` 二跳）

### 三、6 个组合流水线/沉淀技能
14. Pre-Merge Quality Pipeline — 合并前质量门（支持 `--fix` 模式）
15. Bug Resolution Pipeline — bug 闭环修复（动态迭代上限）
16. Test Pipeline — 完整测试流水线（策略→单元→验收→集成→边界）
17. Feature Release Pipeline — 功能发布流水线（6 阶段 SHIP/HOLD）
18. SDLC Orchestrator — 全流程主编排器（需求→上线一条龙）
19. Postmortem & Tech Debt — 复盘与技术债（无指责复盘+债登记）

## 安装步骤

### 方式 1：项目级（团队共享，推荐）
```bash
# 在你的项目根目录
mkdir -p .claude/skills
cp -r /path/to/skillforge/skills/* .claude/skills/
```

### 方式 2：用户级（所有项目可用）
```bash
mkdir -p ~/.claude/skills
cp -r /path/to/skillforge/skills/* ~/.claude/skills/
```

### 方式 3：软链接（单一真相源，改一处全生效）
```bash
# 用户级软链
ln -s /path/to/skillforge/skills ~/.claude/skills-skillforge
```

最终结构（每个技能一个目录）：
```
.claude/skills/
├── bug-hunting/
│   ├── SKILL.md              ← 正文（<2k字，匹配后才加载）
│   ├── references/*.md       ← 深度资料（按需 Read）
│   └── scripts/*.sh          ← 可执行脚本（执行取输出，不进上下文）
├── test-strategy/
├── change-impact-analysis/
└── ... 共 19 个
```

## 如何触发（无需手动）

Claude Code 会**自动语义匹配** frontmatter `description` 里的触发短语：

| 用户说什么 | 自动激活的技能 |
|-----------|--------------|
| "帮我拆解这个需求，理清验收标准" | Requirement Analysis |
| "设计一下这个接口的契约" | Design & API Design |
| "按设计实现退款功能" / "TDD 写这个" | Implementation Guide |
| "改这个方法会影响哪些地方" | Change Impact Analysis |
| "review 这段代码" / "这个 PR 有什么问题" | Code Review Checklist |
| "帮我写测试" / "这个模块怎么测" | Test Strategy |
| "还有没有漏测的边界" | Edge Case Hunting |
| "修这个 bug" / "偶发崩溃查下" | Bug Hunting |
| "这段代码安全吗" / "检查注入风险" | Security Patterns |
| "修完帮我确认没破坏别的" | Regression Acceptance |
| "这个 PR 合并前过质量门" | Pre-Merge Quality（可加"fix and merge"启用 --fix） |
| "这个 bug 彻底修了" | Bug Resolution |
| "完整测试这个功能" | Test Pipeline |
| "这个功能能上线吗" | Feature Release |
| "把这个功能从需求做到上线" | SDLC Orchestrator |
| "这个事故写个复盘" / "盘点技术债" | Postmortem & Tech Debt |

也可手动激活：输入 `/bug-hunting` 等斜杠命令。

## 脚本调用

每个技能的 `scripts/*.sh` 用 `${CLAUDE_SKILL_DIR}` 环境变量定位自己（Claude Code 加载技能时自动设置）。例：
```bash
# 追踪改动的爆炸半径（一跳）
bash ${CLAUDE_SKILL_DIR}/skills/change-impact-analysis/scripts/trace-impact.sh usePlatformStore src/

# 二跳（传递调用方）
bash ${CLAUDE_SKILL_DIR}/skills/change-impact-analysis/scripts/trace-impact.sh usePlatformStore src/ --depth 2

# 扫技术债标记
bash ${CLAUDE_SKILL_DIR}/skills/postmortem-tech-debt/scripts/scan-tech-debt.sh src/
```

## Metrics 累积

组合技能（Pre-Merge / Bug Resolution / Test Pipeline / Feature Release / SDLC Orchestrator）的报告末尾有 `### Metrics` 段。把每次运行的 metrics 块追加到 `skillforge/METRICS.md`，可看趋势：缺陷密度、门禁通过率、覆盖率、bug 收敛速度。

## 验证加载

```bash
# 重启 Claude Code 或等热重载
# 输入 / 看技能列表是否出现 19 个
# 自然语言试触发:
#   "帮我拆解需求" → 应激活 Requirement Analysis
#   "改这个会影响哪些" → 应激活 Change Impact Analysis
```

## 为什么 Claude Code 是最佳适配

- ✅ 原生支持三级渐进加载（元数据~100字常驻 / body<2k 按需 / references 惰性）——装 19 个技能平时只占 ~1.9k 字，不拖慢
- ✅ 自动语义触发（无需 globs 匹配，中文也能命中）
- ✅ scripts/ 脚本执行取输出，源码不进上下文
- ✅ `description` 触发短语机制，支持中英文语义匹配

其他平台（Cursor/Codex）不支持渐进加载，会把规则全量加载进上下文，但**方法论内容完全一致**（见 `cross-platform/cursor/` 和 `cross-platform/codex/`）。
