# Claude Code 用户可用功能总结 — 编程提效与 AI 提准操作清单

> 除了技能机制，Claude Code 还有大量**用户可直接上手**的功能。本文聚焦"编程时快速使用、提高效率、提升 AI 准确性"的操作。
>
> 每条都标注：**是什么 → 怎么用 → 提效/提准 → 何时用**。

---

## 快速导航：按目标选用

| 你的目标 | 用这类功能 |
|---------|-----------|
| **让 AI 更准**（理解项目/上下文） | CLAUDE.md、@引用、/context |
| **省 Token/防跑偏** | /compact、/clear、plan mode |
| **加速重复操作** | 快捷键、auto-accept、斜杠命令 |
| **自动化质量** | /hooks、权限、subagent |
| **接外部工具** | /mcp、后台任务 |
| **版本安全** | worktree、git 集成 |

---

## 一、上下文管理类（提升 AI 准确性）

AI 准确性的核心是**上下文质量**。这类功能控制"AI 看到什么"。

### 1. CLAUDE.md — 项目记忆文件（最强大）

- **是什么**：项目根的 `CLAUDE.md`，Claude 启动自动读，作为持续项目上下文
- **怎么用**：项目根创建 `CLAUDE.md`，写规范/约定/架构/常用命令
- **提准**：⭐⭐⭐ 让 AI 一直知道项目规范，不用每次重复说
- **何时用**：每个项目都该有一个

**模板**：
```markdown
# 项目规范
## 技术栈
- 语言: TypeScript / Python
- 测试: jest --coverage / pytest --cov
- 覆盖率: 行≥80%, 分支≥70%

## 约定
- 命名: camelCase (TS) / snake_case (Py)
- 错误处理: 绝不静默失败，必 logError
- 测试: 新功能必带测试

## 常用命令
- 构建: npm run build
- 测试: npm test
- lint: npm run lint

## 架构
- /src/api — REST 客户端
- /src/lib — 共享工具
- /src/components — UI 组件

## AI 行为
- 改完代码必跑测试
- 不要直接 commit，留给用户
- 涉及金钱/认证逻辑要谨慎
```

**嵌套**：子目录可放自己的 `CLAUDE.md`，就近覆盖（monorepo 友好）。

### 2. @ 文件引用 — 精准注入上下文

- **是什么**：在 prompt 里用 `@文件路径` 引用文件，内容进上下文
- **怎么用**：`帮我重构 @src/payment/refund.ts 里的退款逻辑`
- **提准**：⭐⭐⭐ 让 AI 精准看到目标文件，不用它自己找错
- **何时用**：指定特定文件/目录工作时

**变体**：
- `@文件` — 单文件
- `@目录/` — 整目录
- 多个：`@a.ts @b.ts 对比这两个`

### 3. /context — 查看上下文构成

- **是什么**：查看当前上下文里有什么（技能/CLAUDE.md/历史）
- **怎么用**：输入 `/context`
- **提准**：⭐⭐ 诊断"AI 为什么理解错"——看它实际看到什么
- **何时用**：AI 答非所问时，先 `/context` 查它上下文

### 4. /compact — 压缩对话历史

- **是什么**：主动压缩长对话为摘要，释放上下文
- **怎么用**：输入 `/compact`（可加指令 `/compact 保留支付逻辑讨论`）
- **提准/提效**：⭐⭐ 长会话不跑偏，保留关键信息
- **何时用**：对话很长、AI 开始"忘记"早期内容时

### 5. /clear — 清空重开

- **是什么**：清空对话历史，重新开始（保留 CLAUDE.md/技能）
- **怎么用**：输入 `/clear`
- **提准**：⭐⭐⭐ 切换任务时防"上下文污染"（上一个任务的细节干扰新任务）
- **何时用**：换完全不同的任务时

---

## 二、模式切换类（提效 + 提准）

### 6. Plan Mode（规划模式）— 先想后做

- **是什么**：AI 先出实施计划，你批准后才动手改代码
- **怎么用**：`shift+tab` 切到 plan mode，或输入"先规划再执行"
- **提准**：⭐⭐⭐ 防止 AI 不假思索乱改，方向错了浪费一轮
- **何时用**：复杂改动、多文件变更、不确定方案时

**触发**：大任务前说"进入 plan mode" 或用 `EnterPlanMode`。

### 7. Auto-Accept Edits — 自动接受编辑

- **是什么**：跳过每次编辑确认，AI 连续改文件不打断
- **怎么用**：`shift+tab` 切到 auto-accept 模式
- **提效**：⭐⭐⭐ 批量改动不卡顿
- **何时用**：信任 AI 的批量重构/格式化时；**危险操作仍会问**

### 8. Vim Mode

- **是什么**：编辑框用 vim 键位
- **怎么用**：`/vim` 开关
- **提效**：⭐⭐ vim 用户编辑 prompt 更快

---

## 三、快捷键类（即时操作）

| 快捷键 | 作用 | 提效 |
|--------|------|------|
| `Esc` | 中断当前生成 | ⭐⭐⭐ AI 跑偏立即停，省 Token |
| `Esc Esc`（双击） | 中断 + 回退到上一条编辑 | ⭐⭐⭐ 撤销 AI 刚改的 |
| `shift+tab` | 循环切换模式（默认→auto-accept→plan） | ⭐⭐⭐ 快速换工作方式 |
| `↑` / `↓` | 翻历史 prompt | ⭐⭐ 重发/编辑旧指令 |
| `Ctrl+C` | 取消当前输入 | ⭐⭐ |
| `Tab` | 补全文件名/路径 | ⭐⭐ |

**最高频**：`Esc` 中断（AI 答非所问立即停，别等它生成完浪费 Token）。

---

## 四、斜杠命令类（快速操作）

### 上下文/会话
| 命令 | 作用 |
|------|------|
| `/clear` | 清空历史重开 |
| `/compact` | 压缩历史 |
| `/context` | 查看上下文 |
| `/cost` | 查看本次 Token/费用消耗 |

### 配置
| 命令 | 作用 |
|------|------|
| `/model` | 切换模型（sonnet/opus/haiku） |
| `/config` | 打开设置（权限/模式/缓存） |
| `/hooks` | 查看/管理已加载 Hook |
| `/mcp` | 查看 MCP 服务器状态 |
| `/permissions` | 管理权限规则 |

### 技能/工具
| 命令 | 作用 |
|------|------|
| `/reload-skills` | 热重载技能（改 SKILL.md 后） |
| `/vim` | vim 模式开关 |

### 实用技巧
- **`/cost`** 经常用：监控 Token 消耗，防烧钱
- **`/model`** 切模型：深度推理用 opus，简单操作用 haiku 省 Token

---

## 五、记忆系统（提准，跨会话）

### Memory

- **是什么**：Claude Code 的持久记忆，跨会话记住项目事实/用户偏好
- **怎么用**：让 Claude "记住这个项目用 pnpm 不用 npm"，它会写入记忆
- **提准**：⭐⭐ 跨会话保持一致性，不用每次重申
- **何时用**：项目特定约定、个人偏好

---

## 六、任务委派类（提效，并行）

### Subagent / Task — 委派独立子任务

- **是什么**：把子任务派给独立子 Agent（有自己的上下文），主 Agent 不被污染
- **怎么用**：AI 自动用 Task 工具，或你说"用一个子 agent 去..."
- **提效**：⭐⭐⭐ 大任务分解并行，主上下文不被细节淹没
- **提准**：⭐⭐ 子任务隔离，结果干净
- **何时用**：探索代码、并行审查、独立调研

### /bg — 后台任务

- **是什么**：把长任务丢后台，你继续干别的
- **怎么用**：`/bg` 或任务时选 background
- **提效**：⭐⭐⭐ 长跑任务不阻塞你
- **何时用**：跑测试套件、大规模重构、长 workflow

---

## 七、自动化类（提效 + 质量）

### Hooks — 事件自动化

- **是什么**：在工具执行前后自动跑脚本（PreToolUse/PostToolUse/Stop）
- **怎么用**：`.claude/settings.json` 配 hooks，或用插件
- **提效/提准**：⭐⭐⭐ 自动质量门，不用人盯
- **何时用**：
  - 提交前自动 lint/测试（PreToolUse on git commit）
  - 改完自动审查（PostToolUse on Edit）
  - 任务没完成不让停（Stop hook block）

**示例**（`.claude/settings.json`）：
```json
{
  "hooks": {
    "PreToolUse": [{
      "matcher": "Bash",
      "hooks": [{"type": "command", "command": "python check-dangerous.py"}]
    }]
  }
}
```

### Permissions — 工具权限控制

- **是什么**：allow/ask/deny 控制工具，参数级 `Tool(param:value)`
- **怎么用**：`/permissions` 或 settings.json
- **提准/安全**：⭐⭐⭐ 防 AI 越权（如禁 `git push`、限 `Bash(npm test:*)`）
- **何时用**：自动化/CI 时锁定危险操作

---

## 八、外部工具类（扩展能力）

### MCP — 接外部服务

- **是什么**：Model Context Protocol，接数据库/API/工具（GitHub/Jira/内部系统）
- **怎么用**：`.mcp.json` 配 server，`/mcp` 查状态
- **提效**：⭐⭐⭐ AI 直接查 GitHub issue、查数据库、操作 Jira
- **何时用**：需要 AI 访问外部系统时

### WebFetch / WebSearch

- **是什么**：让 AI 查文档/搜网
- **提准**：⭐⭐⭐ 用最新 API 文档而非记忆（可能过时）
- **何时用**：用新框架/不确定 API 时

---

## 九、版本安全类（提效，防冲突）

### Worktree — 隔离工作区

- **是什么**：git worktree，并行任务互不干扰
- **怎么用**：AI 用 `EnterWorktree`，或你说"在隔离环境改"
- **提效**：⭐⭐⭐ 多任务并行不冲突
- **何时用**：同时做多个改动、子 agent 并行编辑

### Git 集成

- AI 原生理解 git diff/commit/branch
- `@git diff` 引用变更到上下文
- 自动生成 commit message（参考 commit 规范）

---

## 十、提准最佳实践组合（重点）

把上面组合起来，让 AI 显著更准：

### 场景 1：接手新项目
```
1. 读 CLAUDE.md（没就让 AI 帮你生成）
2. /context 确认上下文
3. Plan Mode 先规划再动手
```

### 场景 2：复杂重构
```
1. shift+tab → plan mode（先出方案）
2. 批准后 shift+tab → auto-accept（连续改不打断）
3. Esc 中断跑偏的
```

### 场景 3：长会话
```
1. /context 看占用
2. >80% → /compact 压缩
3. 换任务 → /clear 清空
4. /cost 监控消耗
```

### 场景 4：质量自动化
```
1. 配 PreToolUse hook（提交前自动测试）
2. 配 Stop hook（任务没做完不让停）
3. 配 permissions（锁危险操作）
```

### 场景 5：并行提效
```
1. 大任务 → subagent 分解
2. 长任务 → /bg 后台
3. 多改动 → worktree 隔离
```

---

## 速查：最高 ROI 的 10 个操作

按"投入小、收益大"排序：

| # | 操作 | 一句话 | ROI |
|---|------|--------|-----|
| 1 | **CLAUDE.md** | 写项目规范，AI 一直遵守 | ⭐⭐⭐ |
| 2 | **Esc 中断** | AI 跑偏立即停 | ⭐⭐⭐ |
| 3 | **@文件引用** | 精准指定目标 | ⭐⭐⭐ |
| 4 | **/clear 切任务** | 防上下文污染 | ⭐⭐⭐ |
| 5 | **Plan Mode** | 复杂改动先规划 | ⭐⭐⭐ |
| 6 | **/compact** | 长会话防跑偏 | ⭐⭐ |
| 7 | **/cost** | 监控 Token 烧钱 | ⭐⭐ |
| 8 | **/model** | 深度用 opus，简单用 haiku | ⭐⭐ |
| 9 | **auto-accept** | 批量改不卡顿 | ⭐⭐ |
| 10 | **subagent** | 大任务分解并行 | ⭐⭐ |

---

## 何时用什么（决策树）

```
开始任务
  ├─ 新项目/不熟？ → 写 CLAUDE.md
  ├─ 指定文件？   → @文件引用
  ├─ 复杂改动？   → Plan Mode 先规划
  └─ 简单批量？   → auto-accept 连续改

执行中
  ├─ AI 跑偏？    → Esc 中断
  ├─ 答非所问？   → /context 查上下文
  ├─ 长会话卡？  → /compact 压缩
  └─ 换任务？    → /clear 清空

质量保障
  ├─ 提交前？    → PreToolUse hook 自动测试
  ├─ 怕越权？    → permissions 锁危险操作
  └─ 要并行？    → subagent / worktree

监控
  └─ 烧 Token？  → /cost 查看，/model 切 haiku
```

---

## 与技能机制的配合

这些功能与 SkillForge 技能**互补**：

| 这类功能 | 技能 |
|---------|------|
| 通用提效提准（CLAUDE.md/快捷键） | 通用底座 |
| 技能（bug-hunting 等） | 领域方法论 |

**组合用法**：
- CLAUDE.md 写"PR 前必跑 Pre-Merge Quality Pipeline"
- @文件 + 技能：`用 bug-hunting 审查 @src/payment.ts`
- Plan Mode + Feature Release：先规划再走完整发布流水线

---

## 总结

Claude Code 的用户能力分四档：

| 档次 | 能力 | 投入 |
|------|------|------|
| **即时** | 快捷键（Esc/shift+tab） | 0 配置 |
| **轻量** | 斜杠命令（/clear/compact/cost） | 记命令 |
| **配置** | CLAUDE.md/权限/hooks | 一次性配 |
| **进阶** | subagent/worktree/MCP | 学习曲线 |

**最高 ROI 策略**：先把 CLAUDE.md 写好 + 熟用 Esc 和 @引用，再按需引入斜杠命令和自动化。技能（SkillForge）作为领域方法论叠加其上。

---

> 相关文档：
> - [CLAUDE-CODE-SKILL-MECHANISM.md](CLAUDE-CODE-SKILL-MECHANISM.md) — 技能机制原理
> - [ENABLEMENT-GUIDE.md](ENABLEMENT-GUIDE.md) — 技能启用操作
> - [USAGE-GUIDE.md](USAGE-GUIDE.md) — 框架使用

*这套功能让 Claude Code 从"对话工具"变成"可控、可审计、提效的工程平台"。*
