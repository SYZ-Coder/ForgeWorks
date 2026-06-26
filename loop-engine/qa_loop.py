"""
qa_loop.py - 平台级 QA Loop 编排引擎

一个loop式编排多Agent(审查→修复→测试)直到质量门禁通过的通用引擎。
基于SkillForge的WorkflowEngine构建，可作为任何项目的平台级能力。

使用:
    from platform_agent.qa_loop import QALoop
    qa = QALoop(config_path="config/qa-loop.yaml")
    result = qa.run(change_scope="src/payment/")
"""
from __future__ import annotations
import json
import subprocess
from dataclasses import dataclass, field, asdict
from pathlib import Path
from typing import Optional


@dataclass
class Finding:
    """代码审查发现"""
    severity: str          # Critical / Major / Minor
    file: str
    category: str          # correctness / security / quality / tests
    issue: str
    impact: str = ""
    fix_hint: str = ""
    status: str = "open"   # open / fixed / skipped / escalated
    # [扩展] 置信度阶段产物 (默认值保证旧契约不变)
    confidence: float = 0.0     # 0.0-1.0, confidence-evaluator 打分
    evidence: str = ""          # 支撑置信度的证据 (file:line / 测试结果)
    checklist: list = field(default_factory=list)   # 已核对的 checklist 项
    solution: str = ""          # 修复方案 (bug-fixer 产出, 比 fix_hint 更详细)


@dataclass
class TestDataReport:
    """测试数据准备报告 (test-data-preparer 产出)

    把"测试数据从哪来"显式化: 合成/采样/脱敏/录制回放, 而非硬编码在测试里。
    默认空, 不影响旧路径 (不传 = 无数据准备阶段)。
    """
    sources: list = field(default_factory=list)    # [{type, source, path}]
    coverage: dict = field(default_factory=dict)   # {input_boundary, schema, state} 0-1
    risks: list = field(default_factory=list)      # 脱敏缺口/数据陈旧等风险


@dataclass
class TestStatus:
    """测试状态"""
    total: int = 0
    passed: int = 0
    failed: int = 0
    skipped: int = 0
    coverage_line: float = 0.0
    coverage_branch: float = 0.0
    failures: list = field(default_factory=list)

    @property
    def tests_pass(self) -> bool:
        return self.failed == 0 and self.total > 0


@dataclass
class RoundResult:
    """单轮循环结果"""
    round_num: int
    findings: list[Finding] = field(default_factory=list)
    test_status: Optional[TestStatus] = None
    fixes_applied: list[dict] = field(default_factory=list)
    gate_decision: str = ""      # pass / continue / escalate
    # [扩展] Scope 阶段产物
    scope_report: str = ""        # 修改范围清单 (文件/函数)
    change_plan: str = ""         # 修改方案草案
    # [扩展] Confidence 阶段产物
    confidences: list[dict] = field(default_factory=list)   # {file, confidence, evidence}
    # [扩展] TestData 阶段产物 (test-data-preparer, 插在 Test 前)
    test_data: Optional[TestDataReport] = None


@dataclass
class QALoopResult:
    """完整Loop结果"""
    rounds: list[RoundResult] = field(default_factory=list)
    converged: bool = False
    escalated: bool = False
    final_findings: list[Finding] = field(default_factory=list)
    final_test: Optional[TestStatus] = None
    total_iterations: int = 0

    def summary(self) -> str:
        lines = [
            "QA Loop Complete",
            f"  Iterations: {self.total_iterations}",
            f"  Converged: {'Yes' if self.converged else 'No'}",
            f"  Escalated: {'Yes' if self.escalated else 'No'}",
            f"  Final open issues: {sum(1 for f in self.final_findings if f.status == 'open')}",
        ]
        if self.final_test:
            lines.append(f"  Tests: {self.final_test.passed}/{self.final_test.total} passed")
            lines.append(f"  Coverage: {self.final_test.coverage_line:.0f}% line, {self.final_test.coverage_branch:.0f}% branch")
        return "\n".join(lines)


class QualityGates:
    """质量门禁评估器"""

    def __init__(self, config: dict):
        self.config = config.get("gates", {})

    def evaluate(self, findings: list[Finding], test: Optional[TestStatus]) -> tuple[bool, list[str]]:
        """评估是否通过所有门禁，返回(passed, failed_reasons)"""
        reasons = []
        passed = True

        # 门禁1: 无Critical issue
        if self.config.get("no_critical_issues", True):
            critical_open = [f for f in findings if f.severity == "Critical" and f.status == "open"]
            if critical_open:
                passed = False
                reasons.append(f"{len(critical_open)} open Critical issues")

        # 门禁2: 无Major issue (可选)
        if self.config.get("no_major_issues", False):
            major_open = [f for f in findings if f.severity == "Major" and f.status == "open"]
            if major_open:
                passed = False
                reasons.append(f"{len(major_open)} open Major issues")

        # 门禁3: 测试通过
        if self.config.get("tests_pass", True):
            if test and not test.tests_pass:
                passed = False
                reasons.append(f"{test.failed} test failures")

        # 门禁4: 覆盖率
        cov_config = self.config.get("coverage", {})
        if cov_config.get("enabled", True) and test:
            line_min = cov_config.get("line_pct_min", 80)
            branch_min = cov_config.get("branch_pct_min", 70)
            if test.coverage_line < line_min:
                passed = False
                reasons.append(f"line coverage {test.coverage_line:.0f}% < {line_min}%")
            if test.coverage_branch < branch_min:
                passed = False
                reasons.append(f"branch coverage {test.coverage_branch:.0f}% < {branch_min}%")

        # 门禁5: 置信度阈值 (默认关闭, 启用后所有 fixed 修复须达阈值)
        conf_config = self.config.get("confidence", {})
        if conf_config.get("enabled", False):
            min_conf = conf_config.get("min_threshold", 0.8)
            low_conf = [f for f in findings
                        if f.status == "fixed" and f.confidence < min_conf]
            if low_conf:
                passed = False
                reasons.append(f"{len(low_conf)} fixes below confidence {min_conf}")

        return passed, reasons


def parse_output(agent_name: str, text: str):
    """把 LLM 文本解析为对应数据结构 (按 agent_name 分派, 模块级函数)

    Agent.run 持有此函数作为 parser, 不依赖 QALoop 实例。
    """
    data = _extract_json_static(text)
    if agent_name == "code-reviewer":
        return [Finding(**f) for f in (data or [])]
    if agent_name == "bug-fixer":
        return data or []
    if agent_name == "test-runner":
        return TestStatus(**(data or {}))
    if agent_name == "test-data-preparer":
        return TestDataReport(**(data or {}))
    if agent_name == "confidence-evaluator":
        return data or []
    return data   # scope-analyzer 等 dict


def _extract_json_static(text: str):
    """从 LLM 文本提取 JSON (按最外层结构符配对, 容错)"""
    import re
    text = re.sub(r"```json\s*|\s*```", "", text).strip()
    first_obj = text.find("{")
    first_arr = text.find("[")
    if first_arr != -1 and (first_obj == -1 or first_arr < first_obj):
        opener, closer = "[", "]"
    elif first_obj != -1:
        opener, closer = "{", "}"
    else:
        return None
    start = text.find(opener)
    end = text.rfind(closer)
    if start != -1 and end > start:
        try:
            return json.loads(text[start:end + 1])
        except json.JSONDecodeError:
            return None
    return None


class Agent:
    """一个真正的 agent — 封装角色(.md) + 模型链 + 输出解析, self-contained

    借鉴 Claude Code Markdown Agent: agent = .md 定义的角色 + 模型 + 输出契约。
    Agent 把这三者封装成对象, 可独立 run / 复用 / 测试, 不必走整个 loop。

    用法:
        reviewer = qa.agent("code-reviewer")   # 拿到 agent 对象
        findings = reviewer.run("review src/x") # 独立调用
    """

    def __init__(self, name: str, system_prompt: str, chain, parser=None):
        self.name = name
        self.system_prompt = system_prompt   # 读 agents/<name>.md 的 body
        self.chain = chain                    # FallbackChain (按 yaml agent_models)
        self.parser = parser or (lambda text: parse_output(name, text))

    def run(self, prompt: str, **kw):
        """独立调用 agent: system_prompt + chain.call + 解析 (真正 agent 的 run)"""
        if self.chain is None:
            raise RuntimeError(f"agent '{self.name}' 无模型链 (config agent_models 缺失或无本地 fallback_chain)")
        resp = self.chain.call(prompt, system_prompt=self.system_prompt, **kw)
        text = resp if isinstance(resp, str) else str(resp)
        return self.parser(text)

    @property
    def model(self):
        """当前生效模型 (调试可见)"""
        return self.chain.current_model if self.chain else None

    def __repr__(self):
        m = self.model
        return (f"Agent({self.name}, model={m.provider}/{m.name})"
                if m else f"Agent({self.name}, no-model)")


class QALoop:
    """平台级 QA Loop 编排引擎 (研发闭环提效流水线)

    Loop流程 (扩展为6阶段):
        [0 Scope]      修改范围 + 修改方案草案
        [1 Review]     多视角审查 → Finding[]
        [2 Fix]        修复 open findings, 更新 solution
        [3 Test]       跑测试 + 补缺失, 输出 TestStatus(覆盖率)
        [4 Confidence] 每条修复打置信度(0-1) + 证据 + checklist 核对
        [5 Gate]       门禁: pass / continue(回[2]去重防抖) / escalate(AskUser)
    """

    def __init__(self, config_path: Optional[str] = None, config: Optional[dict] = None,
                 checkpoint_dir: Optional[str] = None,
                 agent_md_dir: Optional[str] = None,
                 call_fn: Optional[callable] = None):
        self.config = config or self._load_config(config_path)
        # 精度预设 (review.precision_preset): 一键套用 ②③④ 杠杆组合, 显式配置优先
        self._apply_precision_preset(self.config)
        self.gates = QualityGates(self.config)
        loop_cfg = self.config.get("loop", {})
        self.max_iterations = loop_cfg.get("max_iterations", 5)
        # 升级: 连续N轮出现新Critical即升级 (默认2)
        self.escalate_on_new_critical = loop_cfg.get("escalate_on_new_critical", 2)
        # 真实 agent 调用层 (注入): call_fn(model, prompt, system_prompt=...) -> text
        # run.py 用 make_llm_call_fn() 注入 (按 provider 用 SDK, 支持中转 base_url)
        self._call_fn = call_fn
        # agent .md 目录 (提取 system_prompt)
        self.agent_md_dir = Path(agent_md_dir) if agent_md_dir else None
        self._agent_runners = {
            "scope-analyzer": self._run_scope_analyzer,
            "code-reviewer": self._run_reviewer,
            "bug-fixer": self._run_fixer,
            "test-data-preparer": self._run_test_data_preparer,
            "test-runner": self._run_tester,
            "confidence-evaluator": self._run_confidence_evaluator,
        }
        # agent -> FallbackChain (按 yaml agent_models 段构建), build_chain 缓存于此
        self._chains: dict = {}
        # 协同点②: HookSystem (可选). 从 yaml hooks 段自动加载 (9 事件, asyncRewake 等).
        # skillforge 不可见时为 None, loop 行为不变 (保持独立部署零依赖).
        self.hooks = None
        if self.config.get("hooks"):
            try:
                from skillforge.src.core.hook_system import HookSystem
                self.hooks = HookSystem()
                self.hooks.register_from_dict(self.config["hooks"])
            except ImportError:
                pass
        # checkpoint 落盘目录 (None=不落盘)
        self.checkpoint_dir = Path(checkpoint_dir) if checkpoint_dir else None
        self._current_iter = 0   # mock 数据按轮次变化用
        # 跨会话记忆文件 (借鉴 Claude Code Memory): 记已修 findings 签名
        self.memory_file = (self.checkpoint_dir / "qa-memory.json"
                            if self.checkpoint_dir else None)
        # 真正的 agent 对象 (封装 .md角色 + 模型链 + 解析): 真实运行走 agent.run()
        self._agents: dict[str, Agent] = {}

    def agent(self, agent_name: str) -> Agent:
        """获取真正的 agent 对象 (封装 .md + 模型 + 解析), 可独立 run/复用/测试

        懒构建: 首次取时读 .md + build_chain + parser, 缓存。
        用法:
            reviewer = qa.agent("code-reviewer")
            findings = reviewer.run("review src/x")  # 不必走整个 loop
        """
        if agent_name not in self._agents:
            self._agents[agent_name] = Agent(
                name=agent_name,
                system_prompt=self._read_agent_system_prompt(agent_name),
                chain=self.build_chain(agent_name),
            )
        return self._agents[agent_name]


    # 精度预设: 一键套用 ②③④ 杠杆组合 (review.precision_preset)
    # 显式 yaml 配置优先 (setdefault), 预设只填用户未显式设置的字段。
    # ① 阈值校准需单独跑 calibrate_threshold.py 测出阈值后写 confidence 门禁。
    PRECISION_PRESETS = {
        # recall-first: 所有精度杠杆关, precision ~71% / recall 100% (默认行为)
        "low": {
            "diff_anchor": False,        # ②
            "verify_findings": False,    # ③
            "skeptic": False,            # ④
            "consensus_min": 1,          # ④
        },
        # balanced: ② loose + ③ verify, 砍最易抓的假阳性 (既有问题 + 投射性), 保 recall
        "balanced": {
            "diff_anchor": True,
            "anchor_mode": "loose",
            "anchor_context": 3,
            "verify_findings": True,
            "skeptic": False,
            "consensus_min": 1,
        },
        # strict: ② strict + ③ + ④ 共识, precision-max (让 recall, 适合自审非门禁)
        "strict": {
            "diff_anchor": True,
            "anchor_mode": "strict",
            "verify_findings": True,
            "skeptic": True,
            "consensus_min": 2,
        },
    }

    @classmethod
    def _apply_precision_preset(cls, config: dict) -> None:
        """按 review.precision_preset 套用杠杆默认值 (显式配置优先)。

        用户在 yaml 里显式写的 review.* 字段不被覆盖 (setdefault); 只填未设置的。
        未知 preset 值忽略并打印提示 (不崩)。
        """
        review_cfg = config.setdefault("review", {})
        preset = review_cfg.get("precision_preset")
        if not preset:
            return
        defaults = cls.PRECISION_PRESETS.get(preset)
        if defaults is None:
            print(f"[precision_preset] 未知值 '{preset}', 可选: {list(cls.PRECISION_PRESETS)}; 跳过")
            return
        for k, v in defaults.items():
            review_cfg.setdefault(k, v)

    def _load_config(self, config_path: Optional[str]) -> dict:
        """加载配置: 优先用 pyyaml 解析完整结构, 无依赖则简单解析"""
        if not config_path:
            return {
                "loop": {"max_iterations": 5},
                "gates": {
                    "no_critical_issues": True,
                    "tests_pass": True,
                    "coverage": {"enabled": True, "line_pct_min": 80, "branch_pct_min": 70},
                },
            }
        path = Path(config_path)
        if not path.exists():
            return {}
        text = path.read_text(encoding="utf-8")
        try:
            import yaml  # 有则用, 支持完整嵌套/agent_models
            loaded = yaml.safe_load(text) or {}
            # 确保关键段存在
            loaded.setdefault("loop", {})
            loaded.setdefault("gates", {})
            loaded.setdefault("agent_models", {})
            loaded.setdefault("confidence", {})
            return loaded
        except ImportError:
            return self._parse_simple_yaml(text)

    def _parse_simple_yaml(self, text: str) -> dict:
        """简单YAML解析(仅支持本项目用的结构)"""
        result = {"loop": {}, "gates": {"coverage": {}}}
        for line in text.split("\n"):
            # 剥离行内注释
            if "#" in line:
                line = line.split("#", 1)[0]
            stripped = line.strip()
            if not stripped or stripped.endswith(":"):
                continue
            try:
                if "max_iterations:" in stripped:
                    result["loop"]["max_iterations"] = int(stripped.split(":", 1)[1].strip())
                elif "line_pct_min:" in stripped:
                    result["gates"]["coverage"]["line_pct_min"] = int(stripped.split(":", 1)[1].strip())
                elif "branch_pct_min:" in stripped:
                    result["gates"]["coverage"]["branch_pct_min"] = int(stripped.split(":", 1)[1].strip())
            except ValueError:
                continue
        return result

    def run(self, change_scope: str = ".", dry_run: bool = True,
            resume: bool = False) -> QALoopResult:
        """运行 QA Loop (6阶段)

        Args:
            change_scope: 变更范围(文件/目录/diff)
            dry_run: True=模拟运行(无真实Agent调用)
            resume: True=从最近 checkpoint 断点续跑
        """
        if resume:
            loaded = self._load_checkpoint()
            if loaded is not None:
                result, all_findings, new_critical_streak = loaded
                start_iter = len(result.rounds) + 1
                print(f"[resume] 从 Round {start_iter} 继续 ({len(all_findings)} findings 已知)")
            else:
                result, all_findings, new_critical_streak, start_iter = QALoopResult(), [], 0, 1
        else:
            result, all_findings, new_critical_streak, start_iter = QALoopResult(), [], 0, 1

        print(f"{'='*55}")
        print(f" QA Loop 启动 (max {self.max_iterations} iterations, dry_run={dry_run})")
        print(f" Scope: {change_scope}")
        if not dry_run:
            print(f" Models: {self._model_summary()}")
        print(f"{'='*55}")

        for iteration in range(start_iter, self.max_iterations + 1):
            round_result = RoundResult(round_num=iteration)
            self._current_iter = iteration
            print(f"\n--- Round {iteration} ---")

            # [0 Scope] 修改范围分析 + 方案草案 (仅首轮)
            if iteration == 1:
                print("  [0/6] Scope Analysis...")
                scope_out = self._agent_runners["scope-analyzer"](change_scope, dry_run)
                round_result.scope_report = scope_out.get("scope_report", "")
                round_result.change_plan = scope_out.get("change_plan", "")
                print(f"        Scope: {round_result.scope_report[:80]}")

            # [1 Review] 多视角审查 → Finding[]
            if iteration == 1 or self._needs_review(all_findings):
                print("  [1/6] Code Review (multi-perspective)...")
                new_findings = self._agent_runners["code-reviewer"](change_scope, dry_run)
                # 去重: 本轮已知 + 跨会话已修 + 跨会话假阳性 (memory) 都不重复报告
                mem = self._load_memory()
                existing_keys = {self._signature(f) for f in all_findings}
                known_fixed = set(mem.get("known_fixed", []))
                known_fp = set(mem.get("known_false_positive", []))
                fresh = [f for f in new_findings
                         if self._signature(f) not in existing_keys
                         and self._signature(f) not in known_fixed
                         and self._signature(f) not in known_fp]
                skipped_known = len(new_findings) - len(fresh) - sum(
                    1 for f in new_findings if self._signature(f) in existing_keys)
                if skipped_known:
                    print(f"        (跨会话 memory: 跳过 {skipped_known} 已知已修/假阳性)")
                # ③ finding 二次验证 (可选, review.verify_findings=true): 独立 agent
                # 反驳每条 raw finding, 丢弃 verdict=kill 的假阳性, 抬 precision
                if fresh and self.config.get("review", {}).get("verify_findings", False):
                    before = len(fresh)
                    fresh = self._run_finding_verifier(fresh, change_scope, dry_run)
                    killed = before - len(fresh)
                    if killed:
                        print(f"        (③ verifier killed {killed} false-positive(s))")
                all_findings.extend(fresh)
                round_result.findings = fresh
                fresh_critical = sum(1 for f in fresh if f.severity == "Critical")
                print(f"        Found {len(fresh)} new ({fresh_critical} critical)")
                # 升级信号: 连续N轮出现新Critical
                if fresh_critical > 0 and iteration > 1:
                    new_critical_streak += 1
                else:
                    new_critical_streak = 0

            # [2 Fix] 修复 open findings, 更新 solution
            open_findings = [f for f in all_findings if f.status == "open"]
            if open_findings:
                print(f"  [2/6] Bug Fix ({len(open_findings)} open)...")
                fixes = self._agent_runners["bug-fixer"](open_findings, dry_run)
                round_result.fixes_applied = fixes
                self._apply_fixes(all_findings, fixes)
                print(f"        Fixed {sum(1 for f in fixes if f.get('status') == 'fixed')}")

            # [3 TestData] 准备测试数据 (fixtures/seeds/cassette/anonymize)
            print("  [3/6] Test Data Prep...")
            test_data = self._agent_runners["test-data-preparer"](change_scope, dry_run)
            round_result.test_data = test_data
            print(f"        Sources: {len(test_data.sources)} "
                  f"({', '.join(s.get('source','?') for s in test_data.sources[:3])})"
                  f"{' | risks: ' + str(len(test_data.risks)) if test_data.risks else ''}")

            # [4 Test] 跑测试 + 覆盖率
            print("  [4/6] Test Run...")
            test_status = self._agent_runners["test-runner"](change_scope, dry_run)
            round_result.test_status = test_status
            print(f"        Tests: {test_status.passed}/{test_status.total}, "
                  f"Cov: {test_status.coverage_line:.0f}% line/{test_status.coverage_branch:.0f}% branch")

            # [5 Confidence] 对每条修复打置信度 + 证据 + checklist 核对
            fixed_findings = [f for f in all_findings if f.status == "fixed" and not f.evidence]
            if fixed_findings:
                print(f"  [5/6] Confidence Eval ({len(fixed_findings)} fixes)...")
                conf_out = self._agent_runners["confidence-evaluator"](fixed_findings, dry_run)
                round_result.confidences = conf_out
                self._apply_confidences(all_findings, conf_out)
                print(f"        Avg confidence: "
                      f"{sum(c.get('confidence',0) for c in conf_out)/max(len(conf_out),1):.2f}")

            # [5 Gate] 门禁评估
            passed, reasons = self.gates.evaluate(all_findings, test_status)
            if passed:
                # 协同点②: Stop hook 可阻止结束 (外部强制继续条件, 仅收紧不放宽)
                if self._stop_hook_blocks():
                    round_result.gate_decision = "continue"
                    print("  ⊘ Gates passed but Stop hook blocked (外部要求继续)")
                else:
                    round_result.gate_decision = "pass"
                    result.converged = True
                    print("  ✓ GATES PASSED")
            else:
                round_result.gate_decision = "continue"
                print(f"  ✗ Gates failed: {', '.join(reasons)}")

            result.rounds.append(round_result)
            self._save_checkpoint(result, all_findings, new_critical_streak, iteration)

            if passed:
                break

            # 升级路径1: 连续N轮新Critical → 升级人工 (经AskUserQuestion)
            if new_critical_streak >= self.escalate_on_new_critical:
                self._escalate(
                    f"连续 {new_critical_streak} 轮出现新 Critical 问题, 自动修复无法收敛", dry_run)
                result.escalated = True
                break

            # 升级路径2: 不收敛 (open未减少)
            if iteration >= 2 and not self._is_converging(result.rounds, all_findings):
                self._escalate("open issues 未收敛, 可能存在循环依赖", dry_run)
                result.escalated = True
                break

        result.total_iterations = len(result.rounds)
        result.final_findings = all_findings
        # 借鉴 Claude Code Memory: 把本轮 fixed findings 签名持久化, 重跑时去重
        self._save_memory(all_findings)
        result.final_test = result.rounds[-1].test_status if result.rounds else None

        if not result.converged and not result.escalated:
            # 升级路径3: 达max_iterations未通过
            self._escalate(f"达到 max_iterations={self.max_iterations} 未收敛", dry_run)
            result.escalated = True

        print(f"\n{'='*55}")
        print(result.summary())
        print(f"{'='*55}")
        return result

    def _apply_fixes(self, findings: list[Finding], fixes: list[dict]):
        """把 fixer 结果写回 findings (status + solution)"""
        fix_map = {}
        for fx in fixes:
            key = fx.get("key", fx.get("file", ""))
            fix_map[key.split(":")[0]] = fx
        for f in findings:
            if f.status == "open" and f.file.split(":")[0] in fix_map:
                fx = fix_map[f.file.split(":")[0]]
                if fx.get("status") == "fixed":
                    f.status = "fixed"
                f.solution = fx.get("solution", fx.get("summary", f.solution))

    def _apply_confidences(self, findings: list[Finding], conf_out: list[dict]):
        """把置信度评估写回 findings — 按 (file, issue) 精确匹配避免同文件冲突"""
        for c in conf_out:
            key = (c.get("file", ""), c.get("issue", ""))
            for f in findings:
                if (f.file, f.issue) == key and not f.evidence:
                    f.confidence = float(c.get("confidence", 0.0))
                    f.evidence = c.get("evidence", "")
                    f.checklist = c.get("checklist", [])
                    break

    def _escalate(self, reason: str, dry_run: bool):
        """升级人工 - 必须经 AskUserQuestion, 不得静默失败

        dry_run 下打印升级信息(不真弹窗); 真实环境应调用 AskUserQuestion。
        """
        print(f"  ⚠ ESCALATION: {reason}")
        if dry_run:
            print("    (dry_run: 不会真正弹出 AskUserQuestion; 生产环境此处会请求用户决策)")
        else:
            # 生产环境集成点:
            #   from claude_code import AskUserQuestion  (或等价 SDK)
            #   AskUserQuestion(questions=[{"question": reason + " 如何处理?", ...}])
            print("    [production] 此处应调用 AskUserQuestion 征求用户决策")

    # ========== checkpoint 断点续跑 ==========
    def _save_checkpoint(self, result: QALoopResult, findings: list[Finding],
                         streak: int, iteration: int):
        """每轮结束把结构化 summary 落盘, 便于断点续跑"""
        if not self.checkpoint_dir:
            return
        self.checkpoint_dir.mkdir(parents=True, exist_ok=True)
        snap = {
            "iteration": iteration,
            "new_critical_streak": streak,
            "findings": [asdict(f) for f in findings],
            "rounds": [
                {
                    "round_num": r.round_num,
                    "findings": [asdict(f) for f in r.findings],
                    "test_status": asdict(r.test_status) if r.test_status else None,
                    "gate_decision": r.gate_decision,
                    "scope_report": r.scope_report,
                    "change_plan": r.change_plan,
                    "test_data": asdict(r.test_data) if r.test_data else None,
                } for r in result.rounds
            ],
            "converged": result.converged,
        }
        (self.checkpoint_dir / "qa-loop-checkpoint.json").write_text(
            json.dumps(snap, indent=2, ensure_ascii=False), encoding="utf-8")

    def _load_checkpoint(self):
        """加载最近 checkpoint, 返回 (result, findings, streak) 或 None"""
        if not self.checkpoint_dir:
            return None
        ckpt = self.checkpoint_dir / "qa-loop-checkpoint.json"
        if not ckpt.exists():
            return None
        snap = json.loads(ckpt.read_text(encoding="utf-8"))
        findings = [Finding(**f) for f in snap.get("findings", [])]
        result = QALoopResult(converged=snap.get("converged", False))
        for r in snap.get("rounds", []):
            rr = RoundResult(round_num=r["round_num"], gate_decision=r["gate_decision"],
                             scope_report=r.get("scope_report", ""),
                             change_plan=r.get("change_plan", ""))
            rr.findings = [Finding(**f) for f in r.get("findings", [])]
            if r.get("test_status"):
                rr.test_status = TestStatus(**r["test_status"])
            result.rounds.append(rr)
        return result, findings, snap.get("new_critical_streak", 0)

    def _load_memory(self) -> dict:
        """加载跨会话记忆: {known_fixed: [signatures], known_false_positive: [signatures], project_constraints: []}

        借鉴 Claude Code Memory — 跨会话记住已修 findings + 已判假阳性的 findings,
        重跑时不重复报。known_false_positive 来自 bug-fixer 标记 status=skipped 的
        findings (团队级假阳性积累, 越用越准; 人工可编辑此文件纠正)。
        """
        if not self.memory_file or not self.memory_file.exists():
            return {"known_fixed": [], "known_false_positive": [], "project_constraints": []}
        try:
            mem = json.loads(self.memory_file.read_text(encoding="utf-8"))
            # 向后兼容: 旧 memory 文件无 known_false_positive 字段
            mem.setdefault("known_false_positive", [])
            return mem
        except (json.JSONDecodeError, OSError):
            return {"known_fixed": [], "known_false_positive": [], "project_constraints": []}

    def _save_memory(self, findings: list[Finding]):
        """把本轮 fixed + skipped findings 签名追加写回 memory (跨会话去重)

        - status=fixed   → known_fixed (重跑不重复报已修)
        - status=skipped → known_false_positive (bug-fixer 判为假阳性, 重跑不再报)
        """
        if not self.memory_file:
            return
        mem = self._load_memory()
        known_fixed = set(mem.get("known_fixed", []))
        known_fp = set(mem.get("known_false_positive", []))
        for f in findings:
            if f.status == "fixed":
                known_fixed.add(self._signature(f))
            elif f.status == "skipped":
                known_fp.add(self._signature(f))
        mem["known_fixed"] = sorted(known_fixed)
        mem["known_false_positive"] = sorted(known_fp)
        self.memory_file.parent.mkdir(parents=True, exist_ok=True)
        self.memory_file.write_text(json.dumps(mem, indent=2, ensure_ascii=False),
                                     encoding="utf-8")

    @staticmethod
    def _signature(f: Finding) -> str:
        """finding 去重签名: file:issue"""
        return f"{f.file}:{f.issue}"

    def _model_summary(self) -> str:
        """汇总各 agent 使用的模型 (调试可见)"""
        am = self.config.get("agent_models", {})
        return ", ".join(f"{k}={v.get('model','?')}" for k, v in am.items()) or "default"

    def build_chain(self, agent_name: str):
        """为指定 agent 构建 FallbackChain (按 yaml agent_models 段)

        内置 FallbackChain + ModelConfig (项目自带)。
        支持: base_url 指向中转代理 = 走中转; 否则按 provider 直连。
        dry_run 下不实际调用, 仅返回 chain 用于 summary。
        """
        if agent_name in self._chains:
            return self._chains[agent_name]
        try:
            from fallback_chain import FallbackChain, ModelConfig
        except ImportError:
            # 无 fallback_chain 模块: 无法构建模型链
            return None
        am = self.config.get("agent_models", {}).get(agent_name)
        if not am:
            return None
        primary = ModelConfig(
            name=am.get("model", "sonnet"),
            provider=am.get("provider", "anthropic"),
            base_url=am.get("base_url"),     # 中转代理: 指向中转地址
            api_key=am.get("api_key"),
        )
        fb_list = am.get("fallbacks", [])
        fallbacks = [ModelConfig(name=f.get("model"), provider=f.get("provider", primary.provider),
                                 base_url=f.get("base_url"), api_key=f.get("api_key"))
                     for f in fb_list]
        chain = FallbackChain(primary=primary, fallbacks=fallbacks, call_fn=self._call_fn)
        self._chains[agent_name] = chain
        return chain

    # ========== 真实 Agent 调用 (注入 call_fn 后生效) ==========

    def _read_agent_system_prompt(self, agent_name: str) -> str:
        """读 agents/<name>.md 的 body 作为 agent 系统提示"""
        if not self.agent_md_dir:
            return ""
        md = self.agent_md_dir / f"{agent_name}.md"
        if not md.exists():
            return ""
        text = md.read_text(encoding="utf-8")
        # 剥离 frontmatter, body 作为 system prompt
        if text.startswith("---"):
            parts = text.split("---", 2)
            return parts[2].strip() if len(parts) >= 3 else text
        return text

    def _invoke_agent(self, agent_name: str, prompt: str, **kw):
        """真实调用 agent — 走真正的 Agent 对象 (封装 .md + 模型链 + 解析)

        生产环境集成点: 需注入 call_fn (run.py make_llm_call_fn)。
        等价于: self.agent(agent_name).run(prompt, **kw)
        """
        ag = self.agent(agent_name)
        if ag.chain is None:
            raise RuntimeError(f"no model chain for '{agent_name}' (config agent_models 缺失或无本地 fallback_chain)")
        result = ag.run(prompt, **kw)
        # 协同点②: PostToolUse hook 审查 agent 输出 (把 agent 调用视为工具)
        self._fire_post_tool_use(agent_name, prompt, result)
        return result

    def _fire_post_tool_use(self, agent_name: str, prompt: str, result) -> None:
        """协同点②: PostToolUse hook 审查 agent 输出 (asyncRewake 审查/反馈)

        hook 失败不影响主流程 (loop 逻辑独立于 hook)。
        """
        if not self.hooks:
            return
        try:
            from skillforge.src.models.hook_schema import HookInput
            hi = HookInput(session_id="qa", cwd=".", tool_name=agent_name,
                           tool_input={"prompt": prompt}, tool_response=result)
            hr = self.hooks.fire("PostToolUse", hi)
            for ctx in (hr.additional_contexts or []):
                print(f"        [hook·PostToolUse] {str(ctx)[:100]}")
        except Exception:
            pass   # hook 失败不影响主流程

    def _stop_hook_blocks(self) -> bool:
        """协同点②: Stop hook 是否阻止结束 (外部可注入强制继续条件, 类 Claude Code Stop Hook block)

        仅当 Gate 已 pass 时检查; hook 可阻止 pass → 强制继续 (更严格, 不可放宽)。
        """
        if not self.hooks:
            return False
        try:
            from skillforge.src.models.hook_schema import HookInput
            sr = self.hooks.fire("Stop", HookInput(
                session_id="qa", cwd=".", stop_hook_active=False))
            return "block" in str(sr.stop_decision or "").lower()
        except Exception:
            return False

    # 注: 输出解析已提为模块级 parse_output()/_extract_json_static(), 由 Agent 持有。
    # _run_multi_perspective_review 等真实路径经 _invoke_agent → Agent.run 统一解析。

    def _needs_review(self, findings: list[Finding]) -> bool:
        """是否需要再次review(有未修的critical时)"""
        return any(f.severity == "Critical" and f.status == "open" for f in findings)

    def _is_converging(self, rounds: list[RoundResult], all_findings: list[Finding]) -> bool:
        """检查是否在收敛: 当前 open 总数 <= 上一轮结束时的 open 数"""
        curr_open = sum(1 for f in all_findings if f.status == "open")
        if len(rounds) < 2:
            return True
        # 用 checkpoint 估算上一轮 open (简化: 若本轮未新增fix则视为未收敛)
        prev = rounds[-2]
        prev_fresh_open = sum(1 for f in prev.findings if f.severity in ("Critical", "Major"))
        return curr_open <= prev_fresh_open + 1   # 允许小幅波动

    # ========== Agent Runner 占位实现 ==========
    # 生产环境应替换为真实Agent调用(通过SkillForge的Agent tool)

    def _run_scope_analyzer(self, scope: str, dry_run: bool) -> dict:
        """scope-analyzer: 分析变更范围 + 修改方案草案"""
        if dry_run:
            return {
                "scope_report": f"变更范围: {scope} (mock: src/pay.ts, src/order.ts)",
                "change_plan": "方案草案(mock): 1) 修 SQL 注入 2) 加 null 检查 3) 补单测",
            }
        return self._invoke_agent("scope-analyzer", f"Analyze change scope: {scope}")

    def _run_test_data_preparer(self, scope: str, dry_run: bool) -> TestDataReport:
        """test-data-preparer: 准备测试数据 (fixtures/seeds/cassette/anonymize)

        把"测试数据从哪来"显式化: 合成/采样/脱敏/录制回放。
        跑在 test-runner 前, 不执行测试本身。
        """
        if dry_run:
            # 首轮: 合成 + 脱敏 + MQ消息源; 后续轮: 复用 (避免重复生成)
            return TestDataReport(
                sources=[
                    {"type": "unit_fixture", "source": "synthetic",
                     "path": f"{scope}/tests/fixtures/cases.json"},
                    {"type": "db_seed", "source": "anonymize",
                     "path": f"{scope}/tests/seeds/orders.sql"},
                    {"type": "api_cassette", "source": "replay",
                     "path": f"{scope}/tests/cassettes/create_order.json"},
                    {"type": "mq_message", "source": "real", "broker": "kafka",
                     "topic": "order-events", "schema": "avro",
                     "note": "testcontainers real kafka + per-test group-id + test-sink topic"},
                ],
                coverage={"input_boundary": 0.9, "schema": 1.0, "state": 0.6, "mq_async": 0.8},
                risks=["orders.sql 仍有未脱敏的 phone 字段"],
            )
        return self._invoke_agent("test-data-preparer", f"Prepare test data for {scope}")

    def _run_reviewer(self, scope: str, dry_run: bool) -> list[Finding]:
        """code-reviewer: 多视角扫描变更找问题

        真实运行: correctness/security/quality/tests 4 视角并行调用 (ThreadPoolExecutor),
        各自独立 agent 调用, 合并 findings (去重)。
        dry_run: 保持原顺序 mock (验证编排逻辑)。

        ④ 精度优化 (可选, review.skeptic / review.consensus_min):
          - review.skeptic=true: 加一个 generalist "skeptic" 视角, 全视角审查 + 反驳优先,
            只报"无法反驳且≥80%确信"的 finding。真 bug 会被专属视角 + skeptic 同时报,
            假阳性通常只被专属视角报 → 共识过滤掉。
          - review.consensus_min (默认1=并集): finding 需被≥N个视角报告才存活。
            调到2 即"专属视角 + skeptic"共识, 抬 precision (让 recall, 当前100%有余量)。
        """
        if dry_run:
            # 首轮有发现, 后续轮无新发现(模拟修复生效)
            return self._mock_findings() if self._current_iter == 1 else []
        # 真实: 多视角并行 (④ 可选加 skeptic 视角)
        review_cfg = self.config.get("review", {})
        perspectives = tuple(review_cfg.get("perspectives",
                                            ("correctness", "security", "quality", "tests")))
        if review_cfg.get("skeptic", False) and "skeptic" not in perspectives:
            perspectives = perspectives + ("skeptic",)
        consensus_min = int(review_cfg.get("consensus_min", 1))
        findings = self._run_multi_perspective_review(scope, perspectives, consensus_min)
        # ② diff 锚定 (可选, review.diff_anchor=true): 丢弃锚不到变更行的 finding,
        # 砍"既有问题被当新 bug"类假阳性 — 真实 PR 场景精度头号杠杆
        if findings and review_cfg.get("diff_anchor", False):
            changed = self._get_changed_lines(scope)
            if changed:   # 拿不到 diff (非 git 仓库/无变更) 时不过滤, 保留 recall
                before = len(findings)
                findings = self._anchor_filter(
                    findings, changed,
                    mode=review_cfg.get("anchor_mode", "loose"),
                    context=review_cfg.get("anchor_context", 3))
                dropped = before - len(findings)
                if dropped:
                    print(f"        (② diff-anchor dropped {dropped} pre-existing/非变更行 finding(s))")
        return findings

    def _run_multi_perspective_review(self, scope: str, perspectives: tuple = (
            "correctness", "security", "quality", "tests"),
            consensus_min: int = 1) -> list[Finding]:
        """并行多视角审查 — N 个独立 agent 调用同时跑

        协同点①: skillforge 可见时用其 WorkflowEngine
        (获得 budget 预算控制 + 单视角失败自动隔离 + structuredOutput 约束输出);
        skillforge 不可见时回退 ThreadPoolExecutor (保持独立部署零依赖).

        合并: consensus_min=1 (默认) = 并集去重; consensus_min≥2 = 共识
        (同一 file:issue 被≥N个视角报告才存活), 抬 precision 让 recall。
        """
        try:
            return self._review_via_workflow(scope, perspectives, consensus_min)
        except ImportError:
            pass

        # === fallback: ThreadPoolExecutor (独立部署, 零 skillforge 依赖) ===
        from concurrent.futures import ThreadPoolExecutor

        def one(perspective: str) -> list[Finding]:
            prompt = self._perspective_prompt(scope, perspective)
            try:
                out = self._invoke_agent("code-reviewer", prompt)
                return out if isinstance(out, list) else []
            except Exception as e:
                print(f"        [{perspective}] reviewer failed: {e}")
                return []

        with ThreadPoolExecutor(max_workers=len(perspectives)) as pool:
            results = list(pool.map(one, perspectives))

        return self._merge_findings(results, consensus_min)

    @staticmethod
    def _perspective_prompt(scope: str, perspective: str) -> str:
        """单视角审查 prompt; skeptic 视角特殊: 全视角 + 反驳优先 (④)"""
        if perspective == "skeptic":
            return (f"Review changes in {scope} from ALL perspectives (security/correctness/"
                    f"quality/tests). For EACH candidate issue, actively try to REFUTE it: "
                    f"can it actually trigger? is it pre-existing? can it be reproduced from "
                    f"the diff alone? Report ONLY findings you CANNOT refute and are ≥80% "
                    f"sure are real. Return ONLY a JSON array of findings: "
                    f'[{{"severity","file","category","issue","impact","fix_hint"}}]. '
                    f"If nothing survives refutation, return [].")
        return (f"Review changes in {scope} from the {perspective} perspective ONLY. "
                f"Return ONLY a JSON array of findings: "
                f'[{{"severity","file","category":"{perspective}","issue","impact","fix_hint"}}]. '
                f"Skip findings outside {perspective}.")

    @staticmethod
    def _merge_findings(perspective_results: list, consensus_min: int = 1) -> list[Finding]:
        """合并多视角 findings — consensus_min=1 并集去重; ≥2 共识 (≥N视角报告才存活)

        纯函数, 便于单测。同 file:issue 只留一条 (首次出现)。
        """
        # 统计每个签名被几个视角报告
        sig_to_finding: dict[str, Finding] = {}
        sig_counts: dict[str, int] = {}
        for findings in perspective_results:
            seen_this_perspective = set()
            for f in (findings or []):
                key = f"{f.file}:{f.issue}"
                if key not in sig_to_finding:
                    sig_to_finding[key] = f
                if key not in seen_this_perspective:   # 同视角内重复不重复计数
                    seen_this_perspective.add(key)
                    sig_counts[key] = sig_counts.get(key, 0) + 1
        # 按 first-seen 顺序输出达共识的
        merged = []
        for key, f in sig_to_finding.items():
            if sig_counts.get(key, 0) >= consensus_min:
                merged.append(f)
        return merged

    # ========== ② diff 锚定 (砍"既有问题被当新 bug"假阳性) ==========

    def _get_changed_lines(self, scope: str) -> dict[str, set[int]]:
        """取 git diff 中新增/修改的行号集合 {file: {line,...}} (不含删除行)。

        用 `git diff --unified=0 -- <scope>`, 解析 hunk header `@@ -a,b +c,d @@`
        取 +c..c+d-1 的新增行号。失败/非仓库/无变更 → 返回 {} (调用方据此跳过锚定)。
        """
        try:
            proc = subprocess.run(
                ["git", "diff", "--unified=0", "--", scope],
                capture_output=True, text=True, timeout=30, cwd=".",
            )
            if proc.returncode != 0:
                return {}
            return self._parse_diff_added_lines(proc.stdout)
        except (OSError, subprocess.SubprocessError):
            return {}

    @staticmethod
    def _parse_diff_added_lines(diff_text: str) -> dict[str, set[int]]:
        """解析 unified diff, 返回每个文件的新增/修改行号 (纯函数, 便于单测)。

        只取 hunk 中以 '+' 开头的行 (新增/修改), 不含删除行。
        """
        import re
        changed: dict[str, set[int]] = {}
        current_file = None
        new_line = 0          # 下一行在新文件中的行号
        hunk_re = re.compile(r"^\+\+\+ b/(.+)$|^\@\@ -\d+(?:,\d+)? \+(\d+)(?:,\d+)? \@\@")
        for line in diff_text.splitlines():
            m = hunk_re.match(line)
            if not m:
                # hunk body
                if current_file and new_line > 0:
                    if line.startswith("+") and not line.startswith("+++"):
                        changed.setdefault(current_file, set()).add(new_line)
                        new_line += 1
                    elif line.startswith("-"):
                        continue   # 删除行, 不增 new_line
                    elif line.startswith(" "):
                        new_line += 1
                continue
            if m.group(1):     # +++ b/<file>
                current_file = m.group(1)
            elif m.group(2):   # @@ -a +c @@
                new_line = int(m.group(2))
        return changed

    @staticmethod
    def _anchor_filter(findings: list[Finding], changed_lines: dict[str, set[int]],
                       mode: str = "loose", context: int = 3) -> list[Finding]:
        """② diff 锚定: 丢弃锚不到变更行的 finding (纯函数, 便于单测)

        - mode="loose" (默认): finding 行号在变更行 ±context 内即视为锚定 (容忍相邻行触发)。
        - mode="strict": finding 必须正好落在变更行上。
        - 解析不出行号 / 无 changed_lines 数据的 finding → 保留 (不误杀, 保 recall)。
        """
        if not changed_lines or not findings:
            return findings

        def parse_line(file_field: str) -> tuple[str, int | None]:
            # file_field 形如 "src/pay.ts:42" 或 "src/pay.ts"
            if ":" not in file_field:
                return file_field, None
            path, _, tail = file_field.rpartition(":")
            try:
                return path, int(tail)
            except ValueError:
                return file_field, None

        kept = []
        for f in findings:
            path, line = parse_line(f.file)
            file_changes = changed_lines.get(path)
            if not file_changes or line is None:
                # 找不到该文件的变更 / 解析不出行号 → 保留 (不误杀)
                kept.append(f)
                continue
            if mode == "strict":
                if line in file_changes:
                    kept.append(f)
            else:  # loose
                if any(abs(line - cl) <= context for cl in file_changes):
                    kept.append(f)
        return kept

    def _review_via_workflow(self, scope: str, perspectives: tuple,
                             consensus_min: int = 1) -> list[Finding]:
        """协同点①: Review 接入 skillforge WorkflowEngine

        获得: budget 预算控制 + 并行(单视角失败自动 null 过滤隔离) + structuredOutput 约束.
        loop 的 _invoke_agent 同步 → 包成 async runner 注入 WorkflowEngine.
        注: skillforge 不可见时本方法抛 ImportError, 由调用方回退.
        """
        import asyncio
        from skillforge.src.core.workflow_dsl import WorkflowEngine

        budget = self.config.get("review", {}).get("budget")   # 可选 token 预算上限
        engine = WorkflowEngine(budget=budget)

        # 注入 async runner: 包 loop 同步 _invoke_agent (已解析为 Finding[])
        async def runner(prompt, opts=None):
            out = self._invoke_agent("code-reviewer", prompt)
            return out if isinstance(out, list) else []
        engine.agent_runner = runner

        async def run():
            # WorkflowEngine.parallel 的 _safe_thunk 只 await coroutine function (async def),
            # 不 await "返回 coroutine 的 lambda"; 故用 async def 工厂造 thunk
            def make_thunk(p):
                async def _t():
                    return await engine.agent(QALoop._perspective_prompt(scope, p))
                return _t
            thunks = [make_thunk(p) for p in perspectives]
            results = await engine.parallel(thunks)   # 单视角失败自动 null 过滤
            return QALoop._merge_findings(results, consensus_min)

        return asyncio.run(run())

    # ========== ③ finding 二次验证器 (review 后, fix 前, 抬 precision) ==========

    def _run_finding_verifier(self, findings: list[Finding], scope: str,
                              dry_run: bool) -> list[Finding]:
        """finding 二次验证器 — 独立 agent 复用 confidence-evaluator, 默认反驳 (③)

        给定 review 产出的 raw findings + 代码范围, 对每条尝试反驳 (能否真触发?
        是否既有问题? 凭 diff 能否复现?), 输出 verdict=keep/kill + evidence。
        kill 的 finding 直接丢弃, 不进 Fix。抬 precision (让 recall, 当前100%有余量)。

        默认关闭 (review.verify_findings=false); dry_run mock: 全 keep (不破坏编排验证)。
        """
        if not findings:
            return findings
        if dry_run:
            # mock: 全 keep (验证器生效但不改变 dry_run 收敛行为)
            return findings
        # 未配 finding-verifier 模型时静默降级 (不崩, 等同未启用), 提示用户补 agent_models
        if self.build_chain("finding-verifier") is None:
            print("        (③ verifier 未配 finding-verifier 模型, 跳过; "
                  "在 agent_models 加 finding-verifier 复用 confidence-evaluator 模型即可启用)")
            return findings
        try:
            verdicts = self._invoke_agent("finding-verifier",
                                          json.dumps([asdict(f) for f in findings]))
        except Exception as e:
            print(f"        (③ verifier failed: {e}; 保留全部 findings)")
            return findings
        return self._apply_verdicts(findings, verdicts)

    @staticmethod
    def _apply_verdicts(findings: list[Finding], verdicts) -> list[Finding]:
        """根据验证器 verdicts 过滤 findings — kill 的丢弃 (纯函数, 便于单测)

        verdicts: [{file, issue, verdict: keep|kill, confidence, evidence}]
        默认 keep (验证器没覆盖的 finding 保留, 不误杀)。
        """
        if not isinstance(verdicts, list):
            return findings
        kill_keys = set()
        for v in verdicts:
            if not isinstance(v, dict):
                continue
            if str(v.get("verdict", "")).lower() == "kill":
                kill_keys.add(f"{v.get('file', '')}:{v.get('issue', '')}")
        return [f for f in findings if f"{f.file}:{f.issue}" not in kill_keys]


    def _run_fixer(self, findings: list[Finding], dry_run: bool) -> list[dict]:
        """bug-fixer: 修复给定的 findings, 产出修复方案(solution)"""
        if dry_run:
            return [{"key": f"{f.file}:{f.issue}", "file": f.file, "status": "fixed",
                     "solution": f"方案: 针对 [{f.category}] {f.issue} 应用 {f.fix_hint}"}
                    for f in findings]
        return self._invoke_agent("bug-fixer", json.dumps([asdict(f) for f in findings]))

    def _run_tester(self, scope: str, dry_run: bool) -> TestStatus:
        """test-runner: 跑测试 + 覆盖率 (首轮1失败, 修复后全过)"""
        if dry_run:
            return self._mock_test_status()
        return self._invoke_agent("test-runner", f"Run tests for {scope}")

    def _run_confidence_evaluator(self, findings: list[Finding], dry_run: bool) -> list[dict]:
        """confidence-evaluator: 对每条修复打置信度(0-1) + 证据 + checklist 核对"""
        if dry_run:
            return [{
                "file": f.file,
                "issue": f.issue,
                "confidence": 0.92,
                "evidence": f"{f.file}: 修改符合 {f.fix_hint}, 单测覆盖该路径",
                "checklist": ["根因已定位", "修复最小化", "回归测试通过"],
            } for f in findings]
        return self._invoke_agent("confidence-evaluator", json.dumps([asdict(f) for f in findings]))

    def _mock_findings(self) -> list[Finding]:
        return [
            Finding(severity="Critical", file="src/pay.ts:42", category="security",
                    issue="SQL injection via string concat", impact="DB breach",
                    fix_hint="use parameterized query"),
            Finding(severity="Major", file="src/pay.ts:88", category="correctness",
                    issue="amount could be null", impact="NPE on payment",
                    fix_hint="add null guard"),
        ]

    def _mock_test_status(self) -> TestStatus:
        # 首轮: 1 失败(critical 导致); 修复后轮: 全过
        if self._current_iter == 1:
            return TestStatus(total=10, passed=9, failed=1, skipped=0,
                              coverage_line=85, coverage_branch=72,
                              failures=[{"name": "test_pay", "error": "SQLi crash"}])
        return TestStatus(total=10, passed=10, failed=0, skipped=0,
                          coverage_line=88, coverage_branch=75)


def main():
    """CLI入口: python qa_loop.py [scope]"""
    import sys
    scope = sys.argv[1] if len(sys.argv) > 1 else "."
    config_path = str(Path(__file__).parent / "config" / "qa-loop.yaml")
    qa = QALoop(config_path=config_path)
    qa.run(change_scope=scope, dry_run=True)  # summary已在run()内打印


if __name__ == "__main__":
    main()
