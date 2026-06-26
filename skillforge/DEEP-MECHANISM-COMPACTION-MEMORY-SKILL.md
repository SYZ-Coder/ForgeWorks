# Claude Code 三大核心机制深度实现分析

> **上下文压缩（Compaction）· 记忆系统（Memory）· Skill 渐进式加载** 的原理、机制、实现步骤与思路。
>
> 结合 Claude Code 真实机制（CHANGELOG/插件分析）+ SkillForge 已实现的源码（`src/core/compaction.py`、`src/core/skill_loader.py`）。

---

## 总览：为什么是这三个

LLM Agent 的核心矛盾是**「能力 vs 上下文窗口」**。这三个机制分别解决：

| 机制 | 解决的矛盾 | 类比 |
|------|-----------|------|
| **Compaction** | 对话太长 vs 窗口有限 | 内存回收/分页换出 |
| **Memory** | 跨会话持久 vs 每次从零 | 持久存储 |
| **Skill 渐进加载** | 能力多 vs 窗口有限 | 虚拟内存按需分页 |

三者协同：Skill 管初始加载量、Compaction 管运行中增长、Memory 管跨会话延续。

---

# 第一部分：上下文压缩（Compaction）

## 1.1 原理

对话历史随工具调用不断增长。当总 Token 接近模型上下文窗口上限时，必须把**旧历史摘要化**，腾出空间，同时**保留近期对话 + 关键信息**让会话能继续。

**核心权衡**：信息损失 vs 窗口续命。压缩不是删除，是**有损摘要**——所以关键是"保留什么"。

## 1.2 Claude Code 的真实机制（CHANGELOG 溯源）

| 版本 | 机制 | 说明 |
|------|------|------|
| 早期 | 同步阻塞压缩 | 压缩时暂停对话几秒 |
| v2.0.64 | **即时压缩** | 改为异步反应式，不阻塞 |
| v2.1.75 | **防抖** | 连续3次仍超限→报错而非烧API |
| v2.1.178 | **压缩用 fallback 链** | 压缩本身是API调用，过载也fallback |
| v2.1.75 | **内存优化** | 压缩后清缓存、剥离子agent重度payload |
| v2.1.128 | **PreCompact/PostCompact Hook** | 可注入要保留的关键信息 |

## 1.3 数据流（压缩触发到完成）

```
每轮对话结束
   │
   ▼
估算 Token（context_usage）
   │
   ├─ < 80% → 继续，不压缩
   │
   └─ ≥ 80% → 触发压缩
            │
            ▼
      ① PreCompact Hook（注入 preserve_keys）
            │
            ▼
      ② 防抖检查（连续压缩次数）
            │
            ├─ ≥ 3 次且仍超限 → 抛 CompactionThrashError（停止）
            │
            └─ 继续
                 │
                 ▼
          ③ 历史分段（保留/压缩/丢弃）
                 │
                 ▼
          ④ LLM 摘要（用小模型，传 preserve_keys）
                 │
                 ▼
          ⑤ 替换 conversation_history
                 │
                 ▼
          ⑥ 重新估算 → 若仍超限，递增计数（下次更可能触发防抖）
                 │
                 ▼
          ⑦ PostCompact Hook（日志/清理）
                 │
                 ▼
          ⑧ 内存清理（清缓存、剥离进度payload）
```

## 1.4 关键算法

### (a) Token 估算

粗略但够用：**4 字符 ≈ 1 Token**（英文）。代码层：

```python
def context_usage(self) -> float:
    total_chars = sum(len(str(m.get("content", ""))) for m in self.conversation_history)
    estimated_tokens = total_chars // 4
    return estimated_tokens / self.context_window   # 0.0 ~ 1.0+
```

> 真实 Claude Code 用 tokenizer 精确算，并对 thinking/tool_use 块单独计（避免低估，导致过早压缩——v2.1.75 修复过这个 bug）。

### (b) 历史分段（保留策略）

最朴素也最有效——**头尾保留，中间压缩**：

```python
def _summarize(self, history, preserve_keys):
    if len(history) <= 10:
        return history   # 太短不压

    preserved = []
    # 头部：system 消息 + 初始上下文（CLAUDE.md 等）
    for msg in history[:2]:
        if msg.get("role") == "system":
            preserved.append(msg)

    # 中间：摘要化（旧对话）
    middle = history[2:-8]
    if middle:
        summary = self._build_summary(middle, preserve_keys)
        preserved.append({"role": "system", "content": f"[Compacted]\n{summary}"})

    # 尾部：最近 8 条原样保留（当前工作上下文）
    preserved.extend(history[-8:])
    return preserved
```

**为什么头尾保留**：
- 头部 system = 项目规范/技能 listing（丢了 AI 就"失忆"）
- 尾部近期 = 当前任务细节（丢了无法继续工作）
- 中间旧轮次 = 价值最低、信息可摘要

### (c) LLM 摘要（生产级）

朴素版是字符串拼接。生产级用 LLM：

```python
def _llm_summarize(self, history, preserve_keys):
    # 用小模型省成本（haiku 而非 opus）
    prompt = f"""Summarize this conversation, preserving:
    - Key decisions and their rationale
    - Files modified and why
    - Unresolved questions
    - These specific items: {preserve_keys}
    
    Conversation: {serialize(history)}"""
    return self.fallback_chain.call(prompt, model_preference="compact")
```

**为什么用小模型**：摘要不需要深度推理，用 haiku 省 10x 成本。这正是 v2.1.178"压缩用 fallback 链"的设计——压缩失败时也能 fallback。

### (d) 防抖（防止烧钱）

最危险的故障模式：**压缩后立刻又涨满 → 再压缩 → 无限循环烧 API**。

```python
class CompactionEngine:
    def __init__(self, threshold=0.8, max_attempts=3):
        self.threshold = threshold
        self.max_attempts = max_attempts
        self._consecutive_compactions = 0

    def compact(self, session):
        self._consecutive_compactions += 1
        if self._consecutive_compactions > self.max_attempts:
            raise CompactionThrashError(
                f"Cannot reduce context after {self.max_attempts} attempts. "
                "Manual intervention required."
            )
        # ... 压缩 ...
        if session.context_usage() <= self.threshold:
            self._consecutive_compactions = 0   # 成功，重置
```

**三挡防护**：插件级 `MAX_FIRINGS=3` + 运行时 `BLOCK_CAP=8` + 防抖 3 次。

## 1.5 实现步骤（自己实现的话）

1. **Token 估算函数**：`4字符≈1token` 起步，精确用 tokenizer
2. **阈值检测**：每轮后 `context_usage() > 0.8` 触发
3. **历史分段**：头尾保留 + 中间摘要（先字符串拼接，后接 LLM）
4. **PreCompact Hook 钩子**：让外部注入 preserve_keys
5. **防抖计数**：连续失败上限，超了抛错
6. **LLM 摘要**：用小模型 + fallback 链
7. **内存清理**：压缩后清 LRU 缓存、剥离进度 payload
8. **PostCompact Hook**：日志/指标

## 1.6 难点与解法

| 难点 | 解法 |
|------|------|
| 保留什么丢什么 | 头尾保留 + 中间摘要；PreCompact Hook 让外部指定 |
| Token 估算不准 | 对 thinking/tool_use 单独计；用真 tokenizer |
| 压缩烧钱（小模型也贵） | 防抖上限；只在真超限时压 |
| 压缩后丢关键信息 | preserve_keys 强制保留；保留 system 头部 |
| 工具 Schema 压缩后失效 | deferred 工具的 schema 持久化（v2.1.89 修复） |

> SkillForge 实现见 `src/core/compaction.py`。

---

# 第二部分：记忆系统（Memory）

## 2.1 原理

Compaction 解决单会话内增长，但**会话结束一切归零**。Memory 解决**跨会话持久化**——记住项目事实、用户偏好、已做决策，下次启动自动恢复。

**核心权衡**：持久化价值 vs 噪音控制。记太多 = MEMORY.md 膨胀污染上下文；记太少 = 跨会话不一致。

## 2.2 Claude Code 的真实机制

- **存储位置**：`~/.claude/projects/<project-hash>/memory/`
- **结构**：**一个事实一个文件**（非一个大 JSON）——便于增删改、Git 追踪
- **文件格式**：Markdown + YAML frontmatter

```markdown
---
name: prefer-pnpm
description: 项目用 pnpm 不用 npm
metadata:
  type: feedback   # user | feedback | project | reference
---

用户偏好该项目使用 pnpm 而非 npm。
**Why:** 避免生成 package-lock.json 与 lockfile 冲突。
**How to apply:** 执行包管理命令时用 pnpm。
```

- **索引**：`MEMORY.md` —— 每行一个指针（`- [标题](file.md) — hook`），**只这个文件加载进上下文**（不是所有记忆全量）

```markdown
# Memory Index
- [Prefer pnpm](prefer-pnpm.md) — 包管理器偏好
- [DB in docker](db-docker.md) — 数据库连接配置
- [Test command](test-command.md) — 测试用 pytest --cov
```

## 2.3 数据流（写入与读取）

```
会话启动
   │
   ▼
读 MEMORY.md 索引（轻量，每行~50字）→ 进系统提示
   │
   ▼
正常对话
   │
   ├─ 用户说"记住X" / Claude 判断非显然事实
   │        │
   │        ▼
   │   检查已有记忆（去重）
   │        │
   │        ├─ 已存在 → 更新该文件
   │        └─ 新的    → 写 memory/<name>.md + 加索引行
   │
   ▼
recall（Claude 需要时按 description 判断相关性，Read 具体文件）
```

## 2.4 四种记忆类型

| type | 含义 | 例子 |
|------|------|------|
| `user` | 用户是谁（角色/专长/偏好） | "用户是后端工程师，偏好函数式风格" |
| `feedback` | 用户给的指导（怎么工作） | "改完代码必跑测试" |
| `project` | 项目事实（非代码可见的） | "这个模块下季度要重写" |
| `reference` | 外部资源指针 | "文档在 Confluence space/xxx" |

**关键约束**：**不记代码已记录的**（结构、git 历史、CLAUDE.md）——那是噪音。只记**非显然的、跨会话有用的**。

## 2.5 何时写记忆（判断逻辑）

记忆系统的难点是"什么该记"。判断流程：

```
用户说了一件事
   │
   ├─ 是临时的、只本次相关？ → 不记
   ├─ 代码/CLAUDE.md 已记录？ → 不记（让用户存那）
   ├─ 是敏感信息（密钥/密码）？ → 不记 + 警告
   └─ 跨会话有用 + 非显然？ → 记
       │
       ├─ 已有同名记忆？ → 更新（不重复）
       └─ 新的？ → 写文件 + 加索引
```

## 2.6 索引设计的关键

**只加载 MEMORY.md，不全量加载所有记忆文件**——这与 Skill 三级加载同源：

- Tier 1：MEMORY.md 索引（每行 ~50 字）始终在上下文
- Tier 2：具体记忆文件，Claude 按需 Read（判断相关时）

这样 100 条记忆也只占 ~5k 字索引，需要时才读细节。

## 2.7 实现步骤

1. **存储目录**：`~/.claude/projects/<project>/memory/`
2. **文件格式**：frontmatter（name/description/type）+ body
3. **索引文件**：MEMORY.md，每行 `- [标题](file.md) — hook`
4. **启动加载**：会话开始读 MEMORY.md 进系统提示
5. **写入判断**：跨会话有用 + 非显然 + 非代码已记录
6. **去重**：写前按 name 检查已有
7. **recall**：Claude 按索引 description 判断相关性，Read 具体文件
8. **过期/纠错**：recall 时若记忆指向的文件已变，标记并提醒

## 2.8 难点与解法

| 难点 | 解法 |
|------|------|
| 记忆膨胀污染上下文 | 只加载索引；细节按需 Read |
| 噪音（记了没用的） | 严格"非显然+跨会话有用"判断 |
| 过期记忆 | recall 时验证文件仍存在；提示用户清理 |
| 敏感信息泄露 | 写入前检查（不记密钥/密码） |
| 重复记忆 | 写前按 name 去重，更新而非新增 |
| 多项目混淆 | 按项目 hash 分目录 |

## 2.9 与 Compaction/Skill 的协同

- Memory 是**跨会话**的，Compaction 是**单会话内**的
- Memory 索引在会话启动加载，**不受 Compaction 影响**（它在 system 头部，压缩时保留）
- Skill 是能力，Memory 是事实——互补

---

# 第三部分：Skill 渐进式加载

## 3.1 原理

装 50 个技能，若全量加载描述 = 占满上下文。借鉴 OS 虚拟内存**按需分页**：只把"页目录"（元数据）常驻，具体页（body/references）用时才加载。

**三级加载**：
- Tier 1：元数据（name+description）始终在系统提示，~100 字/技能
- Tier 2：SKILL.md body，激活时才加载，<2k 字
- Tier 3：references/scripts，按需 Read/Bash，可很大

## 3.2 数据流（发现到使用）

```
会话启动
   │
   ▼
① 扫描 skills/ 目录（含 SKILL.md 的子目录）
   │
   ▼
② 解析每个 SKILL.md 的 frontmatter（name+description）
   │
   ▼
③ 预算管理：2% 上下文窗口（200K→4000字符）
   │
   ├─ 描述总和 < 预算 → 全部进 listing
   └─ 超预算 → 截断 + 警告（可 skillOverrides 控制）
   │
   ▼
④ listing 注入系统提示（对用户不可见）
   │
   ▼
正常对话
   │
   ├─ 用户说话 → Claude 语义匹配 listing
   │     │
   │     ├─ 命中 → Skill 工具加载 Tier 2 body
   │     │         │
   │     │         ├─ body 引用 references/ → Claude Read（Tier 3）
   │     │         └─ body 引用 scripts/   → Claude Bash 执行（源码不进上下文！）
   │     │
   │     └─ 没命中 → 不加载（零开销）
   │
   ▼
文件变化 → 热重载（只通告变更的 delta）
```

## 3.3 关键算法

### (a) 目录扫描发现

```python
def _scan_all_skills(self) -> list[SkillMetadata]:
    skills = []
    seen = set()
    for skill_dir in self.skill_dirs:
        for entry in sorted(skill_dir.iterdir()):
            if not entry.is_dir():
                continue
            skill_md = entry / "SKILL.md"
            if not skill_md.exists():
                continue
            meta = self._parse_skill_metadata(skill_md)
            if meta.name in seen:
                continue   # 邻近解析：先扫到的胜出
            seen.add(meta.name)
            skills.append(meta)
    return skills
```

**邻近解析**：多个目录有同名技能，**先扫到的胜出**——支持 monorepo 子项目就近覆盖。

### (b) frontmatter 解析

```python
def _parse_skill_md(self, path):
    content = path.read_text(encoding="utf-8")
    match = re.match(r"^---\s*\n(.*?)\n---\s*\n?(.*)", content, re.DOTALL)
    if not match:
        return {}, content
    yaml_text, body = match.groups()
    frontmatter = self._parse_simple_yaml(yaml_text)  # 避免 pyyaml 依赖
    return frontmatter, body
```

**只用元数据**（name+description）进 listing，body 留到 Tier 2。

### (c) 预算管理（2% 截断）

最关键的机制——**百分比而非固定值**：

```python
@dataclass
class SkillBudget:
    context_window: int = 200_000
    budget_pct: float = 0.02   # 2%

    @property
    def char_budget(self) -> int:
        return int(self.context_window * self.budget_pct)   # 200K→4000, 1M→20000

    def truncate_listing(self, skills):
        kept, total = [], 0
        for skill in skills:
            listing = skill.to_listing()
            if total + len(listing) > self.char_budget:
                return kept, len(skills) - len(kept)   # 截断 + 报告数量
            kept.append(skill)
            total += len(listing)
        return kept, 0
```

**为什么百分比**：小上下文模型不被淹没（200K→4000），大上下文模型能展示更多（1M→20000）。固定值会两边不讨好。

**演进史**（Claude Code）：250字符 → 1536字符 → **2%上下文窗口**。

### (d) 语义匹配（无独立分类器）

Claude Code **不另训练分类器**。靠 LLM 自身语言理解：
- 系统提示里有所有技能 listing（name+description）
- 用户消息进来，LLM 看"哪个 description 跟这个需求语义相关"
- 相关则调用 Skill 工具加载

**所以 description 质量 = 触发准确性**：

```yaml
# 好：第三人称 + 引号触发短语
description: This skill should be used when the user asks to "fix a bug", "debug an error", "trace a crash"

# 差：模糊
description: Helps with bugs.
```

带引号的具体短语提高命中率（精确语义锚点）。

### (e) 热重载（delta 增量）

改一个 SKILL.md，**不全量重载**，只通告变化那个：

```python
def hot_reload(self) -> SkillDelta:
    current = self._scan_all_skills()
    last_map = {s.name: s for s in self._last_scan}
    current_map = {s.name: s for s in current}

    added = [s for s in current if s.name not in last_map]          # 新增
    removed = [n for n in last_map if n not in current_map]         # 删除
    modified = [s for n,s in current_map.items()
               if n in last_map and self._signature(last_map[n]) != self._signature(s)]
    self._last_scan = current
    return SkillDelta(added=added, modified=modified, removed=removed)
```

**签名**用 `mtime:size`——文件变了就重通告。**省 Token**：不全量重发 listing（每次省 ~600 token）。

## 3.4 三种触发方式

| 触发 | 含义 | 实现 |
|------|------|------|
| `user-slash` | 用户输入 `/技能名` | 解析斜杠 → 直接加载 |
| `claude-proactive` | Claude 自主判断相关 | LLM 看 listing 语义匹配 |
| `nested-skill` | 一个技能引用另一个 | body 里写 "consult <other skill>" → 加载 |

## 3.5 references vs scripts 的关键区别

这是省 Token 的精髓：

| 资源 | 加载方式 | 进上下文？ |
|------|---------|-----------|
| `references/*.md` | Claude **Read** 工具 | ✅ 进（按需） |
| `scripts/*.sh` | Claude **Bash** 执行 | ❌ 源码不进，只取输出 |
| `assets/*` | 文件路径引用 | ❌ 不进 |

scripts 不进上下文——30 个 bug 模式脚本可执行但 0 Token 占用，只取 stdout。这是「虚拟内存换页」的极致版。

## 3.6 实现步骤

1. **目录扫描**：递归找含 SKILL.md 的目录
2. **frontmatter 解析**：只取 name+description（轻量 YAML）
3. **预算计算**：`context_window × 2%`
4. **截断 + 警告**：超预算时截断并报告
5. **listing 注入**：系统提示加一段 "Available skills"
6. **语义匹配**：靠 LLM（无需自己写分类器）
7. **按需加载**：Skill 工具触发时读 body
8. **references/scripts 处理**：Read / Bash 分流
9. **热重载**：文件监控 + delta 计算
10. **预算动态调整**：context_window 变（200K↔1M）时重算

## 3.7 难点与解法

| 难点 | 解法 |
|------|------|
| 技能多了占满上下文 | 2% 预算 + 截断 |
| 触发不准（漏触发/误触发） | description 第三人称+引号短语；skillOverrides 调优 |
| 热重载效率 | delta 增量（不全量重发） |
| 压缩后 schema 丢失 | deferred 工具 schema 持久化 |
| 同名冲突（多目录） | 邻近解析，先到先得 |
| 截断后用户不知情 | 启动警告 + /doctor 查看分布 |

> SkillForge 实现见 `src/core/skill_loader.py` + `src/models/skill_schema.py`。

---

# 第四部分：三者协同与工程价值

## 4.1 三者如何协同

```
会话启动
   │
   ├─ Skill listing（Tier 1，2%预算）── 常驻
   ├─ Memory 索引（MEMORY.md）─────── 常驻
   └─ CLAUDE.md ───────────────────── 常驻
                    │
                    ▼
           【系统提示】（固定开销）
                    │
对话进行 ──→ Token 增长 ──→ >80%? ──→ Compaction 压缩
                    │                    │
                    │              （保留头尾 + system + skills + memory）
                    │                    │
                    ▼                    ▼
           Skill 按需加载 Tier 2/3   Memory 按需 Read
```

**关键不变量**：
- Skill listing + Memory 索引在 **system 头部**，Compaction 时**保留**（不丢能力清单和记忆）
- 只有对话历史中间部分被压缩

## 4.2 共同设计哲学

三者都遵循同一套思想——**索引常驻，详情按需**：

| 机制 | 索引（常驻） | 详情（按需） |
|------|-------------|-------------|
| Skill | name+description listing | SKILL.md body + references |
| Memory | MEMORY.md | 各记忆文件 |
| Compaction | system 头部 | 最近对话 + 摘要 |

这是 LLM Agent 上下文管理的通用范式：**虚拟内存式分页**——页目录常驻，页内容换入换出。

## 4.3 团队/自实现的工程价值

如果你要自建类似系统（如 SkillForge），三个机制的价值：

1. **Compaction**：让长会话不崩——CI 跑长 workflow、复杂调试会话的关键
2. **Memory**：让 Agent 跨会话连续——不用每次重新教项目背景
3. **Skill 渐进加载**：让能力库无限增长——可持续积累领域知识而不拖慢

三者都已在 SkillForge 实现：
- `src/core/compaction.py` — Compaction 引擎（防抖+Hook+预算）
- `src/core/skill_loader.py` — Skill 三级加载（预算+热重载）
- Memory 设计见本文（可按此实现）

## 4.4 关键洞察

> **Claude Code 的上下文管理 = 操作系统内存管理**。
>
> - Skill 渐进加载 = 虚拟内存按需分页
> - Compaction = 内存回收（GC）/ 页面换出
> - Memory = 持久存储（磁盘）
>
> 把 LLM 的上下文窗口当 RAM，把文件系统当磁盘，用这套 OS 级机制管理——这就是 Claude Code 能装那么多能力还不崩的根本原因。

---

> 相关文档：
> - [CLAUDE-CODE-SKILL-MECHANISM.md](CLAUDE-CODE-SKILL-MECHANISM.md) — 技能机制原理
> - [CLAUDE-CODE-FEATURES.md](CLAUDE-CODE-FEATURES.md) — 用户功能总结
> - [CAPABILITIES-MAPPING.md](CAPABILITIES-MAPPING.md) — 能力溯源
>
> 源码实现：
> - `src/core/compaction.py` — Compaction 引擎
> - `src/core/skill_loader.py` — Skill 加载器
> - `src/models/skill_schema.py` — 预算管理
