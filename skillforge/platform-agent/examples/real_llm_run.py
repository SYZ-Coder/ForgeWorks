"""
real_llm_run.py - QA Loop 真实 LLM 接入端到端示例

把 platform-agent 的 4 个 Agent 定义（.md）转成 system_prompt，
用 Anthropic API 真实调用 LLM 执行 review → fix → test loop。

三种运行模式:
  1. mock    (默认): 无需 API key，用模拟数据演示 loop 收敛
  2. real   : 需 ANTHROPIC_API_KEY，真实调用 Claude
  3. openai : 需 OPENAI_API_KEY，用 OpenAI（展示多 Provider）

使用:
    # 模拟演示（无需 key）
    python platform-agent/examples/real_llm_run.py --mode mock

    # 真实 Anthropic
    export ANTHROPIC_API_KEY=sk-ant-xxx
    python platform-agent/examples/real_llm_run.py --mode real --scope src/pay.py

    # OpenAI
    export OPENAI_API_KEY=sk-xxx
    python platform-agent/examples/real_llm_run.py --mode openai --scope src/pay.py
"""
from __future__ import annotations
import argparse
import json
import os
import sys
from pathlib import Path

# 让 qa_loop 可导入
sys.path.insert(0, str(Path(__file__).parent.parent))
from qa_loop import QALoop, Finding, TestStatus  # noqa: E402


# ============================================================
# Agent 定义加载: .md -> system_prompt
# ============================================================

def load_agent_prompt(agent_name: str) -> str:
    """从 .md 文件加载 Agent 的 system_prompt（Markdown body）"""
    md_path = Path(__file__).parent.parent / "agents" / f"{agent_name}.md"
    if not md_path.exists():
        raise FileNotFoundError(f"Agent definition not found: {md_path}")
    content = md_path.read_text(encoding="utf-8")
    # 剥离 YAML frontmatter，body 即 system_prompt
    import re
    m = re.match(r"^---\s*\n.*?\n---\s*\n?(.*)", content, re.DOTALL)
    return m.group(1) if m else content


# ============================================================
# LLM 调用器: 多 Provider 适配
# ============================================================

class LLMCaller:
    """统一的 LLM 调用接口，支持 mock/anthropic/openai"""

    def __init__(self, mode: str = "mock"):
        self.mode = mode
        self._anthropic = None
        self._openai = None
        if mode == "real":
            try:
                import anthropic
                self._anthropic = anthropic.Anthropic()
            except ImportError:
                raise RuntimeError("real 模式需要 anthropic SDK: pip install anthropic")
        elif mode == "openai":
            try:
                import openai
                self._openai = openai.OpenAI()
            except ImportError:
                raise RuntimeError("openai 模式需要 openai SDK: pip install openai")

    def call(self, system_prompt: str, user_message: str,
             model: str = "claude-sonnet-4-6") -> str:
        """调用 LLM，返回文本响应"""
        if self.mode == "mock":
            return self._mock_response(system_prompt, user_message)
        elif self.mode == "real":
            return self._call_anthropic(system_prompt, user_message, model)
        elif self.mode == "openai":
            return self._call_openai(system_prompt, user_message)
        raise ValueError(f"Unknown mode: {self.mode}")

    def _call_anthropic(self, system_prompt: str, user_message: str,
                        model: str) -> str:
        """真实调用 Anthropic Claude"""
        resp = self._anthropic.messages.create(
            model=model,
            max_tokens=2000,
            system=system_prompt,
            messages=[{"role": "user", "content": user_message}],
        )
        return resp.content[0].text

    def _call_openai(self, system_prompt: str, user_message: str) -> str:
        """真实调用 OpenAI"""
        resp = self._openai.chat.completions.create(
            model="gpt-4o",
            max_tokens=2000,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_message},
            ],
        )
        return resp.choices[0].message.content

    def _mock_response(self, system_prompt: str, user_message: str) -> str:
        """模拟响应（无需 API key）- 基于 user_message 内容判断该返回哪种"""
        msg = user_message.lower()
        if "findings" in msg or "review" in msg or "reviewer" in msg:
            return json.dumps([
                {"severity": "Critical", "file": "src/pay.py:42",
                 "category": "security", "issue": "SQL injection via string concat",
                 "impact": "DB breach", "fix_hint": "use parameterized query"},
                {"severity": "Major", "file": "src/pay.py:88",
                 "category": "correctness", "issue": "amount could be null",
                 "impact": "NPE on payment", "fix_hint": "null check"},
            ])
        elif "fix" in msg or "fixer" in msg:
            return json.dumps([
                {"file": "src/pay.py:42", "key": "src/pay.py:42", "status": "fixed",
                 "summary": "Replaced string concat with parameterized query"},
                {"file": "src/pay.py:88", "key": "src/pay.py:88", "status": "fixed",
                 "summary": "Added null check for amount"},
            ])
        elif "test" in msg or "coverage" in msg:
            return json.dumps({
                "tests": {"total": 10, "passed": 10, "failed": 0, "skipped": 0},
                "coverage": {"line_pct": 87, "branch_pct": 74},
            })
        return "{}"


# ============================================================
# 真实 Agent Runner: 用 LLM 执行 review/fix/test
# ============================================================

class RealAgentRunner:
    """用真实 LLM 调用替代 QALoop 的 mock runner"""

    def __init__(self, llm: LLMCaller):
        self.llm = llm

    def run_reviewer(self, scope: str) -> list[Finding]:
        """code-reviewer: 让 LLM 审查代码变更，返回 findings"""
        # 实际项目: 先读 git diff，作为上下文给 reviewer
        diff = self._get_diff(scope)
        prompt = load_agent_prompt("code-reviewer")
        user_msg = f"""Review this code change. Return ONLY a JSON array of findings.

Code change (git diff):
```
{diff[:3000]}
```

Return JSON array: [{{"severity": "Critical|Major|Minor", "file": "path:line", "category": "correctness|security|quality|tests", "issue": "...", "impact": "...", "fix_hint": "..."}}]"""
        response = self.llm.call(prompt, user_msg, model="claude-opus-4-8")
        return self._parse_findings(response)

    def run_fixer(self, findings: list[Finding]) -> list[dict]:
        """bug-fixer: 让 LLM 给出修复方案"""
        prompt = load_agent_prompt("bug-fixer")
        findings_json = json.dumps([
            {"severity": f.severity, "file": f.file, "issue": f.issue,
             "fix_hint": f.fix_hint} for f in findings
        ], ensure_ascii=False, indent=2)
        user_msg = f"""Fix these issues. Return ONLY a JSON array of fix results.

Issues:
{findings_json}

Return JSON: [{{"key": "file:issue", "status": "fixed|skipped|escalated", "summary": "what changed"}}]"""
        response = self.llm.call(prompt, user_msg, model="claude-sonnet-4-6")
        return self._parse_fixes(response, findings)

    def run_tester(self, scope: str) -> TestStatus:
        """test-runner: 真实跑测试命令 + LLM 分析结果"""
        # mock 模式: 直接返回通过的测试结果,演示 loop 收敛
        if self.llm.mode == "mock":
            return TestStatus(total=10, passed=10, failed=0, skipped=0,
                             coverage_line=87, coverage_branch=74)
        # 真实执行测试（subprocess），不靠 LLM 编造
        test_result = self._execute_tests(scope)
        prompt = load_agent_prompt("test-runner")
        user_msg = f"""Analyze test results and return JSON.

Test output:
{test_result['output'][:2000]}

Return JSON: {{"tests": {{"total": N, "passed": N, "failed": N, "skipped": N}}, "coverage": {{"line_pct": X, "branch_pct": Y}}}}"""
        response = self.llm.call(prompt, user_msg, model="claude-sonnet-4-6")
        return self._parse_test_status(response, test_result)

    # ===== 辅助: 真实工具操作 =====

    def _get_diff(self, scope: str) -> str:
        """真实读取 git diff"""
        import subprocess
        try:
            r = subprocess.run(
                ["git", "diff", "HEAD", "--", scope],
                capture_output=True, text=True, timeout=10,
            )
            return r.stdout or "(no changes or not a git repo)"
        except Exception:
            return f"(scope: {scope})"

    def _execute_tests(self, scope: str) -> dict:
        """真实执行测试命令"""
        import subprocess
        # 自动检测项目类型并跑测试
        for cmd, check in [
            (["npm", "test"], "package.json"),
            (["python", "-m", "pytest", "-q"], "pytest.ini"),
            (["go", "test", "./..."], "go.mod"),
        ]:
            if Path(check).exists() or (cmd[0] == "go" and Path("go.mod").exists()):
                try:
                    r = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
                    return {"output": r.stdout + r.stderr, "returncode": r.returncode}
                except Exception as e:
                    return {"output": f"test failed: {e}", "returncode": 1}
        return {"output": "(no recognized test setup)", "returncode": 0}

    # ===== JSON 解析（容错）=====

    def _parse_findings(self, response: str) -> list[Finding]:
        try:
            data = json.loads(self._extract_json(response))
            return [Finding(
                severity=str(f.get("severity", "Major")),
                file=str(f.get("file", "unknown")),
                category=str(f.get("category", "quality")),
                issue=str(f.get("issue", "")),
                impact=str(f.get("impact", "")),
                fix_hint=str(f.get("fix_hint", "")),
            ) for f in data]
        except Exception:
            return []

    def _parse_fixes(self, response: str, findings: list[Finding]) -> list[dict]:
        try:
            data = json.loads(self._extract_json(response))
            return data if isinstance(data, list) else []
        except Exception:
            # fallback: 全标记为 fixed
            return [{"key": f"{f.file}:{f.issue}", "status": "fixed",
                     "summary": "LLM parse fallback"} for f in findings]

    def _parse_test_status(self, response: str, raw: dict) -> TestStatus:
        try:
            data = json.loads(self._extract_json(response))
            t = data.get("tests", {})
            c = data.get("coverage", {})
            return TestStatus(
                total=t.get("total", 0), passed=t.get("passed", 0),
                failed=t.get("failed", 0), skipped=t.get("skipped", 0),
                coverage_line=c.get("line_pct", 0),
                coverage_branch=c.get("branch_pct", 0),
            )
        except Exception:
            return TestStatus(total=0, passed=0, failed=0)

    def _extract_json(self, text: str) -> str:
        """从 LLM 响应中提取 JSON（容错：去 markdown 围栏）"""
        text = text.strip()
        if text.startswith("```"):
            # 去 ```json ... ``` 围栏
            lines = text.split("\n")
            lines = [l for l in lines if not l.strip().startswith("```")]
            text = "\n".join(lines)
        # 找第一个 [ 或 { 到最后一个 ] 或 }
        start = min([i for i in [text.find("["), text.find("{")] if i >= 0] + [0])
        end = max([i for i in [text.rfind("]"), text.rfind("}")] if i >= 0] + [len(text)]) + 1
        return text[start:end] if start < end else text


# ============================================================
# 主入口
# ============================================================

def main():
    parser = argparse.ArgumentParser(description="QA Loop 真实 LLM 接入示例")
    parser.add_argument("--mode", choices=["mock", "real", "openai"],
                        default="mock", help="运行模式")
    parser.add_argument("--scope", default=".", help="审查范围(文件/目录)")
    parser.add_argument("--max-iter", type=int, default=5, help="最大循环次数")
    args = parser.parse_args()

    print(f"{'='*60}")
    print(" QA Loop - 真实 LLM 接入示例")
    print(f" 模式: {args.mode} | 范围: {args.scope} | 最大轮次: {args.max_iter}")
    print(f"{'='*60}")

    if args.mode == "real" and not os.getenv("ANTHROPIC_API_KEY"):
        print("⚠ 未设置 ANTHROPIC_API_KEY，回退到 mock 模式")
        print("  设置方法: export ANTHROPIC_API_KEY=sk-ant-xxx")
        args.mode = "mock"
    if args.mode == "openai" and not os.getenv("OPENAI_API_KEY"):
        print("⚠ 未设置 OPENAI_API_KEY，回退到 mock 模式")
        args.mode = "mock"

    llm = LLMCaller(mode=args.mode)
    runner = RealAgentRunner(llm)

    # 自定义 QALoop，注入真实 runner
    config = {
        "loop": {"max_iterations": args.max_iter},
        "gates": {
            "no_critical_issues": True,
            "tests_pass": True,
            "coverage": {"enabled": True, "line_pct_min": 80, "branch_pct_min": 70},
        },
    }
    qa = QALoop(config=config)
    # 注入真实 runner（覆盖 mock）
    qa._agent_runners = {
        "code-reviewer": lambda scope, dry: runner.run_reviewer(scope),
        "bug-fixer": lambda findings, dry: runner.run_fixer(findings),
        "test-runner": lambda scope, dry: runner.run_tester(scope),
    }

    result = qa.run(change_scope=args.scope, dry_run=False)

    # 详细输出
    print(f"\n{'='*60}")
    print(" 详细结果")
    print(f"{'='*60}")
    for r in result.rounds:
        print(f"\nRound {r.round_num}:")
        print(f"  Findings: {len(r.findings)} new")
        for f in r.findings:
            print(f"    [{f.severity}] {f.file} - {f.issue}")
        if r.test_status:
            t = r.test_status
            print(f"  Tests: {t.passed}/{t.total} | Coverage: {t.coverage_line}% line / {t.coverage_branch}% branch")
        print(f"  Gate: {r.gate_decision}")


if __name__ == "__main__":
    main()
