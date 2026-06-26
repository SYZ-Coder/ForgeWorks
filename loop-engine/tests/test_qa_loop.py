"""LoopEngine 核心单测.

覆盖纯逻辑/可复现路径 (不依赖真实模型):
  - FallbackChain 错误分类与永久切换/立即失败/重试 fallback
  - parse_output 结构化解析 (code-reviewer / test-runner)
  - QualityGates 5 道门禁判定
  - Finding 签名去重
  - dry_run 端到端: 6 阶段编排自动收敛 (exit 0)

运行:
    cd loop-engine && python -m pytest tests/ -q
"""
import sys
import os

# 让 tests/ 能 import 同级目录的 qa_loop / fallback_chain
_HERE = os.path.dirname(os.path.abspath(__file__))
_PARENT = os.path.dirname(_HERE)
if _PARENT not in sys.path:
    sys.path.insert(0, _PARENT)

from qa_loop import QALoop, Finding, TestStatus, QualityGates, parse_output  # noqa: E402
from fallback_chain import (  # noqa: E402
    FallbackChain, ModelConfig, ModelError, ModelErrorType,
)


# ---------- FallbackChain: 错误分类 ----------

def test_classify_error_by_http_status():
    c = FallbackChain.classify_error
    assert c(404) == ModelErrorType.NOT_FOUND
    assert c(429) == ModelErrorType.RATE_LIMIT
    assert c(503) == ModelErrorType.UNAVAILABLE
    assert c(529) == ModelErrorType.OVERLOAD
    assert c(401) == ModelErrorType.AUTH
    assert c(403) == ModelErrorType.AUTH
    assert c(413) == ModelErrorType.REQUEST_SIZE
    assert c(500) == ModelErrorType.INTERNAL
    assert c(999) == ModelErrorType.INTERNAL  # 未知码归为 INTERNAL


def _call_fn_by_name(behavior):
    """构造 call_fn: 按 model.name 查 behavior 决定返回/抛错."""
    def call_fn(model, prompt, **kw):
        b = behavior.get(model.name, "ok")
        if b == "ok":
            return f"resp:{model.name}"
        raise ModelError(ModelErrorType(b), b)
    return call_fn


def test_fallback_permanent_switch_on_not_found():
    # primary 抛 NOT_FOUND -> 永久切到 fallback[0] 并重试成功
    chain = FallbackChain(
        primary=ModelConfig(name="p"),
        fallbacks=[ModelConfig(name="f1")],
        call_fn=_call_fn_by_name({"p": "not_found", "f1": "ok"}),
    )
    resp = chain.call("hi")
    assert resp == "resp:f1"
    assert chain.current_model.name == "f1"      # 已永久切换
    assert chain._permanent_switched is True


def test_fallback_immediate_fail_on_auth():
    # AUTH 立即失败, 不走 fallback
    chain = FallbackChain(
        primary=ModelConfig(name="p"),
        fallbacks=[ModelConfig(name="f1")],
        call_fn=_call_fn_by_name({"p": "auth", "f1": "ok"}),
    )
    try:
        chain.call("hi")
    except ModelError as e:
        assert e.error_type == ModelErrorType.AUTH
    else:
        raise AssertionError("expected ModelError(AUTH) to propagate")


def test_fallback_retry_on_overload():
    # OVERLOAD 可重试 -> 走 fallback 成功
    chain = FallbackChain(
        primary=ModelConfig(name="p"),
        fallbacks=[ModelConfig(name="f1")],
        call_fn=_call_fn_by_name({"p": "overload", "f1": "ok"}),
    )
    assert chain.call("hi") == "resp:f1"


def test_fallback_all_fail_raises_unavailable():
    # 全部 fallback 都 OVERLOAD -> 抛 UNAVAILABLE
    chain = FallbackChain(
        primary=ModelConfig(name="p"),
        fallbacks=[ModelConfig(name="f1"), ModelConfig(name="f2")],
        call_fn=_call_fn_by_name({"p": "overload", "f1": "overload", "f2": "overload"}),
    )
    try:
        chain.call("hi")
    except ModelError as e:
        assert e.error_type == ModelErrorType.UNAVAILABLE
    else:
        raise AssertionError("expected UNAVAILABLE after all fallbacks fail")


# ---------- parse_output: 结构化解析 ----------

def test_parse_output_code_reviewer():
    text = """```json
    [{"severity":"Critical","file":"src/pay.ts:42","category":"security",
      "issue":"SQL injection","impact":"DB breach","fix_hint":"parameterize"}]
    ```"""
    findings = parse_output("code-reviewer", text)
    assert len(findings) == 1
    assert isinstance(findings[0], Finding)
    assert findings[0].severity == "Critical"
    assert findings[0].file == "src/pay.ts:42"
    assert findings[0].status == "open"   # 默认值


def test_parse_output_test_runner():
    text = '{"total": 42, "passed": 40, "failed": 2, "coverage_line": 85.0, "coverage_branch": 72.0}'
    ts = parse_output("test-runner", text)
    assert isinstance(ts, TestStatus)
    assert ts.total == 42 and ts.failed == 2
    assert ts.tests_pass is False   # failed>0


def test_parse_output_invalid_returns_empty():
    # 无法解析的文本: code-reviewer 返回 [], test-runner 返回空 TestStatus
    assert parse_output("code-reviewer", "no json here") == []
    ts = parse_output("test-runner", "no json here")
    assert isinstance(ts, TestStatus) and ts.total == 0


# ---------- QualityGates: 门禁判定 ----------

def _gates_config(**overrides):
    cfg = {
        "no_critical_issues": True,
        "no_major_issues": False,
        "tests_pass": True,
        "coverage": {"enabled": True, "line_pct_min": 80, "branch_pct_min": 70},
    }
    cfg.update(overrides)
    return {"gates": cfg}


def test_gate_blocks_on_open_critical():
    gates = QualityGates(_gates_config())
    findings = [Finding(severity="Critical", file="a", category="security", issue="x", status="open")]
    passed, reasons = gates.evaluate(findings, None)
    assert passed is False
    assert any("Critical" in r for r in reasons)


def test_gate_blocks_on_test_failure():
    gates = QualityGates(_gates_config())
    test = TestStatus(total=10, passed=9, failed=1)
    passed, reasons = gates.evaluate([], test)
    assert passed is False
    assert any("test" in r for r in reasons)


def test_gate_blocks_on_low_coverage():
    gates = QualityGates(_gates_config())
    test = TestStatus(total=10, passed=10, failed=0, coverage_line=70, coverage_branch=75)
    passed, reasons = gates.evaluate([], test)
    assert passed is False
    assert any("line coverage" in r for r in reasons)


def test_gate_passes_when_all_fixed_and_green():
    gates = QualityGates(_gates_config())
    findings = [Finding(severity="Critical", file="a", category="security", issue="x", status="fixed")]
    test = TestStatus(total=10, passed=10, failed=0, coverage_line=88, coverage_branch=75)
    passed, reasons = gates.evaluate(findings, test)
    assert passed is True
    assert reasons == []


def test_gate_confidence_threshold():
    cfg = _gates_config(confidence={"enabled": True, "min_threshold": 0.8})
    gates = QualityGates(cfg)
    findings = [Finding(severity="Critical", file="a", category="security",
                       issue="x", status="fixed", confidence=0.5)]
    test = TestStatus(total=10, passed=10, failed=0, coverage_line=90, coverage_branch=80)
    passed, reasons = gates.evaluate(findings, test)
    assert passed is False
    assert any("confidence" in r for r in reasons)


# ---------- Finding 签名去重 ----------

def test_signature_is_file_colon_issue():
    f = Finding(severity="Major", file="src/pay.ts:42", category="correctness", issue="null")
    assert QALoop._signature(f) == "src/pay.ts:42:null"


# ---------- dry_run 端到端 ----------

def test_dry_run_converges(tmp_path):
    """dry_run 模式: 6 阶段编排自动收敛 (Round1 Gate fail -> Round2 pass)."""
    config_path = os.path.join(_PARENT, "config", "qa-loop.yaml")
    qa = QALoop(
        config_path=config_path,
        checkpoint_dir=str(tmp_path),          # 隔离 checkpoint + memory
        agent_md_dir=os.path.join(_PARENT, "agents"),
        call_fn=None,                          # dry_run 不调模型
    )
    result = qa.run(change_scope="src/sample/", dry_run=True)
    assert result.converged is True
    assert result.escalated is False
    assert result.total_iterations >= 1
    # 收敛后无 open issue
    assert all(f.status != "open" for f in result.final_findings)
    # 跨会话 memory 已落盘
    assert (tmp_path / "qa-memory.json").exists()


# ---------- 假阳性记忆闭环 (⑤) ----------

def test_memory_persists_false_positives(tmp_path):
    """bug-fixer 标记 skipped 的 finding 应写入 known_false_positive, 重跑不再报。"""
    qa = QALoop(
        config_path=os.path.join(_PARENT, "config", "qa-loop.yaml"),
        checkpoint_dir=str(tmp_path),
        agent_md_dir=os.path.join(_PARENT, "agents"),
        call_fn=None,
    )
    fp = Finding(severity="Minor", file="src/x.ts:1", category="quality",
                 issue="speculative nit", status="skipped")
    fixed = Finding(severity="Critical", file="src/pay.ts:42", category="security",
                    issue="SQL injection", status="fixed")
    qa._save_memory([fp, fixed])

    mem = qa._load_memory()
    assert "src/x.ts:1:speculative nit" in mem["known_false_positive"]
    assert "src/pay.ts:42:SQL injection" in mem["known_fixed"]
    # known_false_positive 与 known_fixed 互不污染
    assert "src/x.ts:1:speculative nit" not in mem["known_fixed"]


def test_memory_backward_compat_no_fp_field(tmp_path):
    """旧 memory 文件 (无 known_false_positive 字段) 能正常加载并补默认值。"""
    import json
    mem_path = tmp_path / "qa-memory.json"
    mem_path.write_text(json.dumps({"known_fixed": ["a:b"], "project_constraints": []}),
                        encoding="utf-8")
    qa = QALoop(checkpoint_dir=str(tmp_path), call_fn=None)
    mem = qa._load_memory()
    assert mem["known_fixed"] == ["a:b"]
    assert mem["known_false_positive"] == []   # 向后兼容补默认


def test_review_skips_known_false_positive_signature(tmp_path):
    """review 去重应跳过 known_false_positive 签名 (逻辑等价: 命中即过滤)。"""
    qa = QALoop(
        config_path=os.path.join(_PARENT, "config", "qa-loop.yaml"),
        checkpoint_dir=str(tmp_path),
        agent_md_dir=os.path.join(_PARENT, "agents"),
        call_fn=None,
    )
    fp = Finding(severity="Minor", file="src/x.ts:1", category="quality",
                 issue="speculative nit", status="skipped")
    qa._save_memory([fp])
    known_fp = set(qa._load_memory().get("known_false_positive", []))
    assert QALoop._signature(fp) in known_fp   # 该签名会被 review 阶段过滤掉


# ---------- ③ finding 验证器: verdict 过滤 ----------

def test_apply_verdicts_kills_marked_findings():
    """verdict=kill 的 finding 被丢弃, keep/未覆盖的保留 (默认 keep 不误杀)。"""
    findings = [
        Finding(severity="Critical", file="a:1", category="security", issue="real bug"),
        Finding(severity="Minor", file="b:2", category="quality", issue="speculative"),
        Finding(severity="Major", file="c:3", category="correctness", issue="maybe"),
    ]
    verdicts = [
        {"file": "b:2", "issue": "speculative", "verdict": "kill", "confidence": 0.3},
        {"file": "a:1", "issue": "real bug", "verdict": "keep", "confidence": 0.95},
        # c:3 未给 verdict → 默认 keep
    ]
    kept = QALoop._apply_verdicts(findings, verdicts)
    assert len(kept) == 2
    files = [f.file for f in kept]
    assert "b:2" not in files    # killed
    assert "a:1" in files and "c:3" in files


def test_apply_verdicts_handles_garbage_verdicts():
    """verdicts 非法/非 dict/非 list 时不崩, 全保留。"""
    findings = [Finding(severity="Minor", file="a:1", category="quality", issue="x")]
    assert QALoop._apply_verdicts(findings, None) == findings
    assert QALoop._apply_verdicts(findings, "not a list") == findings
    assert QALoop._apply_verdicts(findings, [{"not": "verdict"}]) == findings


# ---------- ④ 多视角共识合并 ----------

def test_merge_findings_union_default():
    """consensus_min=1: 并集去重 (任一视角报的都留), 同签名只留一条。"""
    a = [Finding(severity="Critical", file="a:1", category="security", issue="sql")]
    b = [Finding(severity="Major", file="b:2", category="correctness", issue="null"),
         Finding(severity="Critical", file="a:1", category="security", issue="sql")]  # 重复
    merged = QALoop._merge_findings([a, b], consensus_min=1)
    assert len(merged) == 2   # a:1 去重, b:2 新增


def test_merge_findings_consensus_drops_single_perspective():
    """consensus_min=2: 只被1视角报的 finding 被砍 (假阳性), 被2视角报的留存 (真 bug)。"""
    only_security = [Finding(severity="Critical", file="a:1", category="security",
                            issue="real bug")]   # 假阳性: 仅1视角
    skeptic = [Finding(severity="Critical", file="a:1", category="skeptic",
                      issue="real bug"),         # 真 bug: 2视角共识
               Finding(severity="Minor", file="c:9", category="skeptic",
                       issue="fp")]              # 仅 skeptic
    # 视角: security 报 a:1; skeptic 报 a:1 + c:9
    merged = QALoop._merge_findings([only_security, skeptic], consensus_min=2)
    assert len(merged) == 1
    assert merged[0].file == "a:1"   # a:1 被2视角报 → 留; c:9 仅1视角 → 砍


def test_merge_findings_counts_distinct_perspectives_not_duplicates():
    """同视角内重复报同一签名不重复计数 (共识看视角数非条数)。"""
    dup_in_one = [Finding(severity="Critical", file="a:1", category="security", issue="x"),
                  Finding(severity="Critical", file="a:1", category="security", issue="x")]
    other = []
    # a:1 被1视角(security)报多次, 但只有1个视角 → consensus_min=2 应砍
    merged = QALoop._merge_findings([dup_in_one, other], consensus_min=2)
    assert merged == []


def test_perspective_prompt_skeptic_is_refutation_first():
    """skeptic 视角 prompt 含 REFUTE 关键词 (区别于专属视角 prompt)。"""
    sp = QALoop._perspective_prompt("src/x", "skeptic")
    assert "REFUTE" in sp and "ALL perspectives" in sp
    cp = QALoop._perspective_prompt("src/x", "security")
    assert "security perspective ONLY" in cp and "REFUTE" not in cp


# ---------- ② diff 锚定 ----------

def test_parse_diff_added_lines_extracts_only_added():
    """解析 unified diff: 只取 + 行, 不取删除行, 多 hunk 正确累加。"""
    diff = (
        "diff --git a/src/pay.py b/src/pay.py\n"
        "--- a/src/pay.py\n"
        "+++ b/src/pay.py\n"
        "@@ -10,3 +10,4 @@\n"
        " ctx\n"
        "-old\n"
        "+new\n"
        "+added\n"
        "@@ -20,2 +21,2 @@\n"
        " keep\n"
        "-bad\n"
        "+good\n"
    )
    changed = QALoop._parse_diff_added_lines(diff)
    # src/pay.py 新增行: 第一 hunk new_line 从 10, ctx(10)→new_line 11, +new(11)→+added(12);
    # 第二 hunk new_line 从 21, keep(21)→+good(22)
    assert changed == {"src/pay.py": {11, 12, 22}}


def test_parse_diff_added_lines_empty_on_no_diff():
    assert QALoop._parse_diff_added_lines("") == {}


def test_anchor_filter_strict_keeps_only_changed_lines():
    findings = [
        Finding(severity="Critical", file="src/pay.py:11", category="security", issue="new bug"),
        Finding(severity="Minor", file="src/pay.py:99", category="quality", issue="pre-existing"),
    ]
    changed = {"src/pay.py": {11, 12}}
    kept = QALoop._anchor_filter(findings, changed, mode="strict")
    assert len(kept) == 1 and kept[0].file == "src/pay.py:11"   # 99 是既有, 砍


def test_anchor_filter_loose_keeps_adjacent():
    """loose 模式: 变更行 ±context 内的 finding 也留 (相邻行触发的真 bug)。"""
    findings = [
        Finding(severity="Critical", file="src/pay.py:13", category="security", issue="adjacent"),
        Finding(severity="Minor", file="src/pay.py:50", category="quality", issue="far"),
    ]
    changed = {"src/pay.py": {11, 12}}
    kept = QALoop._anchor_filter(findings, changed, mode="loose", context=3)
    # 13 距 11/12 ≤3 → 留; 50 远 → 砍
    assert len(kept) == 1 and kept[0].file == "src/pay.py:13"


def test_anchor_filter_preserves_unparseable_and_unknown_file():
    """解析不出行号 / 文件不在 diff → 保留 (不误杀, 保 recall)。"""
    findings = [
        Finding(severity="Minor", file="src/pay.py", category="quality", issue="no line"),   # 无行号
        Finding(severity="Minor", file="other.ts:5", category="quality", issue="other file"),
    ]
    changed = {"src/pay.py": {11}}
    kept = QALoop._anchor_filter(findings, changed, mode="strict")
    assert len(kept) == 2   # 都保留


def test_anchor_filter_noop_without_changed_lines():
    """无 changed_lines 数据 → 全保留 (避免无 diff 时误杀)。"""
    findings = [Finding(severity="Minor", file="a:1", category="quality", issue="x")]
    assert QALoop._anchor_filter(findings, {}, mode="strict") == findings


# ---------- 精度预设 (review.precision_preset) ----------

def test_precision_preset_balanced_sets_levers():
    """balanced 预设: ② loose + ③ on, ④ off。"""
    cfg = {"review": {"precision_preset": "balanced"}}
    QALoop._apply_precision_preset(cfg)
    r = cfg["review"]
    assert r["diff_anchor"] is True and r["anchor_mode"] == "loose"
    assert r["verify_findings"] is True
    assert r["skeptic"] is False and r["consensus_min"] == 1


def test_precision_preset_strict_sets_all_levers():
    """strict 预设: ② strict + ③ + ④ consensus_min=2。"""
    cfg = {"review": {"precision_preset": "strict"}}
    QALoop._apply_precision_preset(cfg)
    r = cfg["review"]
    assert r["anchor_mode"] == "strict"
    assert r["verify_findings"] is True and r["skeptic"] is True and r["consensus_min"] == 2


def test_precision_preset_explicit_config_wins():
    """用户显式配置优先于预设 (setdefault 不覆盖)。"""
    cfg = {"review": {"precision_preset": "strict", "consensus_min": 1}}  # 用户显式要1
    QALoop._apply_precision_preset(cfg)
    assert cfg["review"]["consensus_min"] == 1   # 用户值, 不被预设的 2 覆盖
    # 其余字段仍按预设填
    assert cfg["review"]["verify_findings"] is True and cfg["review"]["anchor_mode"] == "strict"


def test_precision_preset_unknown_is_ignored():
    cfg = {"review": {"precision_preset": "turbo"}}
    QALoop._apply_precision_preset(cfg)   # 不崩, 不改 review
    assert cfg["review"].get("diff_anchor") is None


def test_precision_preset_low_is_all_off():
    cfg = {"review": {"precision_preset": "low"}}
    QALoop._apply_precision_preset(cfg)
    r = cfg["review"]
    assert r["diff_anchor"] is False and r["verify_findings"] is False
    assert r["skeptic"] is False and r["consensus_min"] == 1
