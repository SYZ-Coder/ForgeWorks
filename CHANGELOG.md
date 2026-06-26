# Changelog

All notable changes to ForgeWorks are documented here. The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html) (pre-1.0: minor may break).

## [Unreleased]

### Added
- Review precision improvements: `loop-engine/experiment/calibrate_threshold.py` — sweeps the reviewer's confidence threshold against the 10-seed gold standard and recommends the lowest threshold meeting a target precision (default 90%). Documented in `experiment/REPRODUCE.md`.
- 3 unit tests for the false-positive memory round-trip (`test_memory_persists_false_positives`, `test_memory_backward_compat_no_fp_field`, `test_review_skips_known_false_positive_signature`).

### Changed
- Cross-session memory (`qa_loop.py`) now persists bug-fixer `skipped` findings as `known_false_positive` signatures, and the review phase suppresses them on subsequent runs — team-level false-positive accumulation. Backward-compatible with existing `.qa-memory.json` files.

### Added (review precision ③④ — default-off, opt-in)
- **③ Finding verifier** — new `finding-verifier` agent ([`agents/finding-verifier.md`](loop-engine/agents/finding-verifier.md)) runs between Review and Fix when `review.verify_findings: true`. It independently tries to refute each raw finding (default kill), dropping false positives before they reach the bug-fixer. Raises single-run precision at some recall cost (recall is 100% with margin). Gracefully no-ops if no `finding-verifier` model is configured.
- **④ Skeptic perspective + consensus merge** — `review.skeptic: true` adds a generalist refutation-first perspective; `review.consensus_min` (default 1=union) sets how many perspectives must report a finding for it to survive (2 = "specialized + skeptic" consensus). Pure-function `_merge_findings` + `_perspective_prompt` for testability.
- 6 new unit tests (24 total): verdict filtering, garbage-verdict resilience, union/consensus merge, distinct-perspective counting, skeptic prompt content.

### Added (review precision ② — diff anchoring, default-off, opt-in)
- **② Diff anchor filter** — `review.diff_anchor: true` runs `git diff` on the scope, parses added lines (`_parse_diff_added_lines`), and drops findings not anchored to a changed line (`_anchor_filter`, `loose` ±context default / `strict`). Kills "pre-existing issue flagged as new bug" false positives — the #1 FP source in real PRs. No-ops gracefully when not in a git repo or no diff. `code-reviewer.md` output now includes `changed_lines` and an "anchor to changed lines" guardrail. 6 new unit tests (30 total).
- Note: ② cannot be ablated on the 10-seed gold standard (whole-file review, no diff) — measure it on real PRs.

### Added (precision presets + tuning guide)
- **`review.precision_preset`** — one-click bundles for the ②③④ levers: `low` (recall-first, default), `balanced` (② loose + ③), `strict` (② strict + ③ + ④ consensus). Explicit per-field config overrides the preset (`setdefault`). 5 new unit tests (35 total).
- **[`docs/PRECISION-TUNING.md`](docs/PRECISION-TUNING.md)** — guide covering all five levers, presets, measurement scripts, and precision/recall tradeoffs. Linked from README.
- `config/qa-loop.yaml` documents all `review.*` precision knobs (commented, default-off).

### Added
- `ruff.toml` lint config (real-bugs-only bar: syntax + undefined names + pyflakes) and a CI lint step.
- `.env.example` documenting all `${VAR}` env refs (`RELAY_API_KEY`, experiment vars, optional test-data sources).
- `loop-engine/experiment/REPRODUCE.md` — how to reproduce the validation numbers (recall 100% / precision 71% / root-cause 100%) with your own model access, including the gold-standard `bug_seeds.py` and the gotchas already solved in `llm_call.py`.
- `docs/` — the 5 generated guides + `INTRODUCTION.md` + `COMPLETE-GUIDE.md` moved here to declutter the repo root.

### Changed
- Resolved `qa_loop.py` duplication: `skillforge/platform-agent/qa_loop.py` is now explicitly documented as a legacy 4-stage variant; `loop-engine/qa_loop.py` is the canonical 6-stage, tested implementation (banner added to `platform-agent/README.md`).
- README links updated to point at `docs/` and the new reproduce guide.

### Fixed
- Real bug in `skillforge/src/core/hook_system.py` `_parallel_execute`: referenced `hook` out of scope inside the loop (the `results` list was dead code, the return re-computed futures). Rewritten to build and return results correctly, behavior-preserving.
- Removed dead variables (`summary_parts`, `name_words`, unused `postu_result`) and unused imports across `loop-engine/` and `skillforge/` (ruff autofix).

### Open-source readiness (initial)
- Open-source readiness: `LICENSE`, `.gitignore`, `CONTRIBUTING.md`, `SECURITY.md`, `CODE_OF_CONDUCT.md`, CI workflow.
- `loop-engine/requirements.txt` and `loop-engine/pyproject.toml` (installable packaging).
- `loop-engine/tests/test_qa_loop.py` — 15 unit tests covering FallbackChain error classification, `parse_output`, `QualityGates`, Finding dedup signature, and dry_run end-to-end convergence.
- Real sample bug seed under `loop-engine/src/sample/` for `--no-dry-run` runs.
- GitHub Issue / PR templates.

## [0.1.0] - 2026-06-23

### loop-engine (product)
- 6-stage QA loop: Scope → Review → Fix → TestData → Test → Confidence → Gate.
- 6 Markdown-defined agents with independent model chains.
- Multi-perspective parallel review (correctness/security/quality/tests).
- 5 test-data strategies × 4 sources (incl. Kafka real broker, PII anonymization).
- `FallbackChain` with error-classified retry (overload retry / not-found permanent switch / auth immediate fail).
- Cross-session memory (`.qa-memory.json`), checkpoint resume (`--resume`), escalation via AskUserQuestion.
- Optional synergy with skillforge: WorkflowEngine review (budget + isolation) and HookSystem (PostToolUse / Stop), silent fallback to zero-dependency.
- Experiment validation: 50 real LLM calls, recall 100% / precision 71% (vs 36% bare) / root-cause fix 100% (5/5 incl. hard race).

### skillforge (framework)
- 12 core engines: AgentLoop+Hook, SkillLoader (3-tier progressive), 6-layer Permission, asyncRewake, Convention plugins, ToolSearch, FallbackChain, WorkflowDSL, Git Worktree isolation, Compaction, Markdown Agent definitions, Tool(param:value) rules.
- SDK (Session/ToolRegistry/ModelAdapter/EventBus), CLI, 11 skills (7 atomic + 4 composite).
- 4 enterprise config templates (strict/lax/sandbox/managed).
- Cross-platform adapters for Claude Code / Cursor / Codex / opencode.

### Known limitations (reference implementations)
- `fallback_chain._default_call`, `WorkflowEngine._default_agent_runner`, `hook_system._execute_prompt_hook`, `compaction._summarize` are placeholder/reference implementations — wire real LLM/SDK before production use. See README "Reference vs production" table.

[Unreleased]: https://github.com/SYZ-Coder/ForgeWorks/compare/v0.1.0...HEAD
[0.1.0]: https://github.com/SYZ-Coder/ForgeWorks/releases/tag/v0.1.0
