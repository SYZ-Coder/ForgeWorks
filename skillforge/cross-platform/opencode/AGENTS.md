# AGENTS.md — opencode Project Instructions

> This file provides 19 AI-coding skills as always-on instructions for [opencode](https://opencode.ai).
> Covers the full SDLC: requirement → design → implementation → review → test → bug-fix → regression → release → retrospective.
> All content is plain Markdown — opencode reads AGENTS.md on every request.

## How to Use These Skills

opencode loads `AGENTS.md` automatically on every request. When a task matches one of the
sections below, apply that skill's methodology. You can also reference a section explicitly:
"apply the Bug Hunting skill to this error".

### Install locations
- **Project-level** (team-shared): `AGENTS.md` in the repo root — committed, everyone gets it
- **Global** (all your projects): `~/.config/opencode/AGENTS.md` (macOS/Linux) or `%APPDATA%\opencode\AGENTS.md` (Windows)
- Project-level **overrides** global — put the most-relevant subset in project, full set in global

### opencode custom agents (optional)
opencode also supports per-purpose subagents via `agent.md` files. To run a single skill as a
dedicated agent, copy that skill's section from this file into `opencode/agent/<skill>.md` with
frontmatter:
```
---
description: <skill trigger phrase>
mode: subagent
---
<skill methodology pasted here>
```
Otherwise, keeping all 19 skills in this single `AGENTS.md` is simpler and uses one always-on context.

---

## Skill 1: Bug Hunting

**When**: debugging, fixing bugs, tracing errors, investigating unexpected behavior.

### Methodology
1. **Reproduce**: exact error + conditions + confirm reproducibility
2. **Trace**: reverse call chain from error point, trace data flow, map all trigger paths
3. **Root cause**: what invariant is broken? Confidence 0-100. Find ALL edge cases.
4. **Fix the root cause**, not the symptom — minimal and targeted
5. **Verify**: run tests, check regressions, confirm all triggers addressed

### Common Bug Patterns
- **Null/Undefined**: dereference, uninitialized, unchecked None return, `?.` overuse
- **Race conditions**: shared mutation, check-then-act (TOCTOU), deadlock, stale read, lost update
- **Memory/resource**: leak, exhaustion, unbounded growth, double-free, use-after-free
- **Logic**: wrong comparison (`=`vs`==`), off-by-one, boolean inversion, missing break, integer division
- **Error handling**: empty catch, catch-too-broad, swallowed error, unjustified fallback, mock-in-prod
- **Input validation**: missing checks, injection, type confusion, encoding, path traversal
- **State**: drift, orphan, stale, partial, circular
- **API**: unexpected response, timeout unhandled, retry-without-limit, missing idempotency

**Confidence scoring**: fix only if confidence ≥ 80.

---

## Skill 2: Test Strategy

**When**: writing tests, planning test strategy, improving coverage.

### Methodology
1. **Target analysis**: public interfaces, classify (pure/stateful/async/IO), map input domains
2. **Category selection**: unit / integration / property / edge-case / error-path
3. **Priority**: P0 critical paths | P1 common scenarios | P2 edge/error | P3 defensive
4. **Coverage targets**: line ≥80% (P0/P1), branch ≥70%. Don't chase 100%.

### Test Patterns
- **Unit**: happy path, error path, boundary (min/max/zero/empty)
- **Stateful**: initial state, transitions, invalid transitions, recovery
- **Async**: resolution, rejection, timeout, concurrency, cancellation
- **Property**: roundtrip, commutativity, associativity, idempotency
- **AAA**: Arrange-Act-Assert, ONE behavior per test

### Coverage Strategies
1. Gap-fill (existing tests, low coverage)
2. Priority-driven (new modules)
3. Error-path-first (critical systems)
4. Dependency-driven (large codebases)

---

## Skill 3: Edge Case Hunting

**When**: checking for missing test scenarios, boundary conditions, "what could go wrong".

### Categories
- **Boundary**: 0/empty/null, max/min, negative, overflow, off-by-one, Unicode, very-large
- **State transition**: boundaries, concurrent modification, interrupted (partial), circular, re-entrancy
- **Environmental**: timing/race, scale, locale/timezone, platform, network (partition/latency/loss), resource limits
- **Hidden assumptions**: input format, external service behavior, ordering, resource availability, concurrency

### Checklist
- [ ] Numeric: 0, 1, -1, INT_MAX/MIN, NaN/Infinity, division-by-zero, overflow
- [ ] String: empty, single, null-vs-empty, whitespace, Unicode, very-long
- [ ] Concurrency: two writers, torn read, double-invoke, cancellation, deadlock
- [ ] File/IO: not found, permission, disk-full, path-traversal, symlink loops

---

## Skill 4: Code Review Checklist

**When**: reviewing code, PRs, auditing quality.

### Five Quality Patterns
1. **Adversarial verify**: spawn skeptics to REFUTE each finding. Default refuted if uncertain.
2. **Perspective-diverse**: correctness / security / performance / reproducibility lenses.
3. **Judge panel**: N independent approaches, score, synthesize.
4. **Loop-until-dry**: keep hunting until K rounds find nothing new. Dedup against `seen`.
5. **Completeness critic**: final pass — what's missing?

### Confidence (only report ≥80)
0: false positive | 25: maybe | 50: real but minor | 75: highly confident | 100: confirmed

### Do NOT report
- Pre-existing issues (check git blame)
- Pedantic nitpicks
- Issues a linter catches
- Speculation you can't validate from the diff

---

## Skill 5: Security Patterns

**When**: checking security, finding vulnerabilities, auditing secure coding.

### Nine Pattern Checks
1. Command injection (`os.system`, `subprocess(shell=True)`, `exec()`)
2. XSS (`innerHTML`, `dangerouslySetInnerHTML`)
3. eval (`eval(`, `new Function(`)
4. Insecure deser (`pickle.loads`, `yaml.load`)
5. SQL injection (string-concat queries, f-strings in SQL)
6. Hardcoded secrets (API keys/passwords/tokens)
7. Path traversal (`../`, user path joins)
8. Weak crypto (MD5/SHA1 for passwords)
9. Disabled TLS (`verify=False`, `rejectUnauthorized:false`)

### OWASP Classes
Injection | XSS/CSRF/SSRF | Broken auth | Crypto failures | Insecure deser | Config | Vulnerable deps

**Severity**: Critical (RCE/breach) / High (priv-esc) / Medium (info-leak) / Low (hardening)

---

## Skill 6: Integration Testing

**When**: writing integration tests, testing service interactions, contract testing, mock strategy, test environment.

### Methodology
1. **Identify integration points**: service calls (REST/gRPC), DB, queues, external APIs, shared state
2. **Choose boundary**: narrow (component + direct deps) first, broaden as confidence grows
3. **Dependency strategy** (per dep):
   - **Real**: own DB/queue (testcontainers) — catches schema/transaction bugs mocks miss
   - **Mock**: external APIs you don't control
   - **Fake**: in-memory implementation (sqlite)
   - **Record/Replay**: capture real responses (VCR-style)

### Contract Testing (Consumer-Driven)
- Consumer records expectations → contract.json (Pact)
- Provider verifies contract in CI → fails BEFORE deploy on breaking change

### Pitfalls
- ❌ Over-mocking → tests pass but production breaks
- ❌ Shared state between tests → flaky
- ❌ Real external calls without timeout → slow/flaky
- ❌ No cleanup → state pollution

### Flakiness Prevention
Explicit timeouts | Poll not sleep | Each test self-cleans | Randomize test order in CI

---

## Skill 7: Acceptance Testing

**When**: verifying software against business requirements, BDD/Gherkin, user stories, acceptance criteria, functional testing.

### Core Principle: Business-Driven
- Business language, not code jargon
- Map to user stories / requirements
- Answer: "Does this meet the business need?"
- Living specification

### Methodology
1. **Extract acceptance criteria**: Given / When / Then per requirement
2. **Define user stories**: As a <role>, I want <capability>, so that <value>
3. **Choose format**: BDD Gherkin / Spec-by-Example / Checklist / Example Mapping
4. **Map business flows** end-to-end (Order → Pay → Ship → Refund)

### BDD / Gherkin
```gherkin
Feature: Payment Refund
  Scenario: Full refund within 30 days
    Given an order placed 20 days ago, fully paid
    When customer requests full refund
    Then refund equals order total
    And order status becomes "refunded"

  Scenario: Refund after 30 days rejected
    Given an order placed 45 days ago
    When customer requests refund
    Then request rejected with "refund period expired"
```

### Good vs Bad Criteria
- ❌ "Test the refund function" / "verify it works" / "check API returns 200"
- ✅ "Full refund within 30 days" / "rejected with clear error after 30 days"

### BDD Frameworks
JS: Cucumber.js | Python: Behave/pytest-bdd | Java: Cucumber-JVM | Ruby: Cucumber | .NET: SpecFlow

---

## Platform Agent: QA Loop (Orchestrated Quality)

**When**: the user asks to "run QA loop", "automated quality pipeline", "review then fix then test", or wants a platform-level loop that drives a change to production-readiness.

Act as a **QA Orchestrator**: coordinate review → fix → test in a **converging loop** until quality gates pass. You execute the phases yourself sequentially (applying the skills above), capping at 5 iterations.

### The Loop
```
[Analyze] → [Review] → [Fix] → [Test] → [Gate Check]
                                            │
                                     pass? ──┼── yes → DONE
                                            no → back to [Fix]
```

### Per Round
1. **Review** (Code Review Checklist + Security Patterns): find high-confidence (≥80) issues. Return `{severity, file:line, category, issue, impact, fix_hint}`.
2. **Fix** (Bug Hunting): minimal root-cause fix per finding. Skip false positives; escalate architectural ones.
3. **Test** (Test Strategy): run tests scoped to change, measure coverage (line ≥80%, branch ≥70%).
4. **Gate**: loop back if open Critical OR test failures OR coverage below target. Stop when all pass.

### Guardrails
- Cap at 5 iterations — do not loop forever
- Escalate if not converging (issue count not decreasing) or repeated new Criticals
- Never silence issues by deleting/disabling code
- Final report: rounds run, issues found vs fixed, coverage, unresolved

---

---

## Skill 8: Requirement Analysis

**When**: decomposing/clarifying a requirement before design/coding — "analyze requirement", "break down", "clarify requirements", "acceptance criteria upfront", "INVEST", "definition of done".

### Methodology
1. **Restate** in your own words (who/what/why). Can't restate = ambiguous → flag
2. **INVEST** stories: Independent, Negotiable, Valuable, Estimable, Small, Testable
3. **Ambiguity hunt** → clarification backlog (what's NOT stated). Never guess — list as question
4. **Acceptance criteria upfront** (Given/When/Then) before design — covers happy + failure paths, concrete/testable
5. **Impact scope**: modules/deps/downstream consumers touched
6. **DoD**: explicit "done" checklist

**Gate**: READY FOR DESIGN only when clarifications resolved + criteria written + DoD defined.

---

## Skill 9: Design & API Design

**When**: "design the solution", "API design", "data model", "architecture decision", "ADR", "contract-first", "OpenAPI", "review this design".

### Methodology
1. **Restate problem** (carry forward acceptance criteria + impact scope)
2. **Contract-first API**: endpoints, request/response schemas, **error catalog**, idempotency, versioning → OpenAPI/JSON Schema
3. **Data model**: entities, indexes, constraints, migration (backward-compatible? rollback?), PII
4. **ADR** per non-trivial decision: Context / Options / Decision / Consequences
5. **Adversarial review**: correctness / failure / scale / change / security lenses

**Design smells (reject)**: no error contract / breaking change w/o migration / tight coupling / hidden side effects / premature optimization / real decision w/o ADR.

**Gate**: DESIGN APPROVED only when contract satisfies all acceptance criteria + error catalog complete + migration path defined.

---

## Skill 10: Implementation Guide

**When**: "implement this feature", "write the code", "TDD", "red green refactor", "follow the design", "implement the API contract".

### Methodology
0. **Carry forward**: API contract + acceptance criteria + impact scope — if any missing, stop, go back
1. **TDD loop**: Red (failing test encoding ONE behavior) → Green (minimum code to pass, no YAGNI) → Refactor (improve structure, tests stay green)
2. **Contract-driven**: implement exactly to contract — every error-catalog case → path + test; contract wrong → back to Design, don't silently diverge
3. **Small commits**: one behavior = one commit; Conventional Commits (`feat:`/`fix:`/`refactor:`/`test:`/`docs:`/`chore:`); each revertable
4. **Isolate** concurrent work (worktree); **align to conventions** (match existing style)
5. **Pre-review self-check**: all criteria have passing tests; no untracked TODO; no debug logs; lint+type-check pass; ran Change Impact must-run set

**Gate**: READY FOR REVIEW only when every criterion has a passing test + contract exact + lint/type clean.

---

## Skill 11: Change Impact Analysis

**When**: "what will this change affect", "impact analysis", "regression risk", "blast radius", "what depends on this", "breaking change risk".

### Core Principle: Change Is a Graph, Not a Diff
Trace the dependency graph — callers of changed code, readers of changed data, consumers of changed contracts — don't discover breakage in prod.

### Methodology
1. **Change surface**: classify — additive (low) / modifying signature (breaking) / **modifying behavior same signature (HIGHEST, silent) / removing (breaking)**
2. **Trace blast radius**: direct callers / transitive callers / data consumers / contract consumers / external consumers (flag unknowns)
3. **Test impact**: must-run set (exercise changed code) + must-update set (assert old-now-changed behavior)
4. **Data & config**: migration backward-compat? rollback? feature flags? backfill?
5. **Doc & contract**: API docs/OpenAPI, changelog, consumers to notify, monitoring
6. **Risk score 0-100** → PROCEED | PROCEED WITH FULL REGRESSION | HOLD

---

## Skill 12: Regression Acceptance

**When**: "verify the fix", "regression test", "did this break anything", "confirm no regression", "smoke test after change", "post-fix verification".

### Methodology
1. **Carry forward**: the change + acceptance criteria (must still pass) + blast radius from Change Impact
2. **Verify the change**: reproduction case passes, matches contract, edge cases addressed
3. **Must-run regression set** (blast radius): green; for each must-update failure → decide obsolete-assertion vs real regression
4. **Smoke critical paths**: the bug path + crown-jewel flows + touched integration points
5. **Re-verify acceptance**: no previously-passing scenario may break
6. **Decision**: ACCEPTED (merge) | REJECTED (loop back)

### Distinguishing real regression vs obsolete-assertion
- **Obsolete** (update test): encoded OLD behavior intentionally changed (confirm via ADR) → update test
- **Real regression** (change wrong): asserts behavior that should NOT have changed → reject
- **Uncertain**: default to real regression, investigate (safety first)

**Gate**: merge/release only when change verified + must-run green + smoke pass + no previously-passing acceptance scenario broken.

---

## Skill 13: Release Ops

**When**: "deploy this", "release to production", "rollout", "canary", "rollback plan", "go-live", "ship to prod".

### Core Principle: Ship Safely, Verify Alive, Plan to Undo
Staged rollout (not big-bang) + post-deploy health (golden signals) + rollback plan decided BEFORE deploy. Can't roll back → can't safely ship.

### Methodology
1. **Pre-deploy readiness**: Feature Release SHIP + Regression ACCEPTED + Change Impact risk/consumers
2. **Rollback plan** (before deploy): how to undo / reversible? / trigger threshold (metric) / authority. No clean path → feature flag or don't ship
3. **Staged rollout**: feature flag (safest) / canary (1→10→50→100%) / staged ring / blue-green
4. **Monitoring before traffic**: golden signals + alerts at rollback thresholds + on-call
5. **Deploy** per strategy; check gates; fail → pause/rollback
6. **Post-deploy health**: latency/errors/traffic/saturation + **business KPIs** + smoke critical paths
7. **Rollback** if unhealthy → execute pre-decided plan → post-mortem
8. **Communicate**: notify consumers, publish changelog

**Mobile (Android/iOS)**: cannot un-ship → feature flags = PRIMARY rollback lever. 3-tier: flag (instant) → halt rollout → hotfix (days). Watch crash%/ANR over 72h.

---

## Skill 14: Pre-Merge Quality Pipeline

**When**: "review before merge", "pre-merge check", "quality gate", "before I merge this PR", "ready to merge".

### Pipeline (ordered)
1. **Code Review Checklist**: ≥80-confidence issues in diff. Gate: list Critical before proceeding
2. **Edge Case Hunting**: boundary/exception gaps on changed code
3. **Security Patterns**: 9 pre-filters + OWASP on changed lines. Always Critical/High → block

**Gate (PASS)**: no open Critical (any stage) + no High security + P0 edges have tests.

Run on `git diff` scope only. Default = finding only.

**Fix mode (`--fix`)**: after Stage 3, apply safe mechanical fixes (null guards, parameterized queries, escape output, remove debug logs, explicit error returns, weak-crypto→bcrypt), one `fix:` commit each, then **re-run the full pipeline** and re-evaluate gate. Never auto-fix: architectural/design (route to Design), security judgment (authz/SSRF), ambiguous logic, money/auth without clear single fix, edge gaps (need tests). Cap 2 fix iterations.

---

## Skill 15: Bug Resolution Pipeline

**When**: "fix this bug completely", "bug resolution", "root cause and fix", "investigate and resolve", "end-to-end bug fix".

### Pipeline (ordered, closed loop)
1. **Bug Hunting — locate root cause**: reproduce, trace, confidence ≥80, find ALL edge cases
2. **Fix root cause** (minimal): address ALL triggers; worktree if concurrent
3. **Code Review Checklist — review the fix DIFF**: breaks behavior? missed edges? Gate: no Critical
4. **Test Strategy — verify + regression**: relevant tests + reproduction test + edge-case tests + dependents. Gate: all pass, no regressions

**RESOLVED** only when all 4 gates pass. Any fail → loop back.

**Iteration policy (dynamic, replaces hard 3-cap)**: continue only while converging — root-cause confidence rising toward ≥80, regressions shrinking, no new Criticals introduced by the fix. Stop early if: confidence stuck <80 after 2 iters, new Critical each iteration, or regressions not shrinking across 2 iters → escalate (route to root-cause/Design). Soft ceiling 5 iterations → escalate regardless. A 1-iter simple bug exits fast; a hard bug runs longer IF converging.

Never skip Stage 1 — fixing without root cause = symptom patch.

---

## Skill 16: Test Pipeline

**When**: "run full tests", "complete testing", "test pipeline", "test this feature end-to-end", "comprehensive testing".

### Pipeline (ordered)
1. **Test Strategy**: classify target, select categories, P0-P3, coverage targets (line ≥80%, branch ≥70%). Gate: user confirms
2. **Unit tests** (P0/P1): generate + run + coverage
3. **Acceptance**: Given/When/Then, BDD .feature
4. **Integration**: dependency strategy, contract tests, testcontainers/compose
5. **Edge Case Hunting**: boundary/exception gaps

**Gate (COMPLETE)**: strategy confirmed + unit coverage met + acceptance pass + integration green + edge gaps tested or documented.

Stage 1 must run first — never skip strategy.

---

## Skill 17: Feature Release Pipeline

**When**: "release a feature", "ship this feature", "feature launch", "go-live checklist", "pre-release checks".

### Pipeline (ordered)
1. **Code Review Checklist**: ≥80 issues. Gate: resolve Critical
2. **Test Strategy — unit**: Gate: line ≥80%, branch ≥70% (P0/P1)
3. **Acceptance Testing**: Gate: all scenarios pass
4. **Integration Testing**: Gate: green, contracts verified
5. **Edge Case Hunting**: Gate: P0 edges tested
6. **Security Patterns**: Gate: no Critical/High

**SHIP** only if all 6 gates pass. **HOLD** if any fails — report blocked stage. Superset of Pre-Merge (adds unit/acceptance/integration).

---

## Skill 18: SDLC Orchestrator

**When**: "take this from requirement to production", "full lifecycle", "end to end", "ship this feature completely", "from spec to prod".

Master pipeline walking a feature from raw requirement to production release in one trigger. Superset of all pipelines.

### Pipeline (ordered)
1. **Requirement Analysis** (What/Why): decompose, acceptance criteria upfront. Gate: clarifications resolved
2. **Design & API Design** (How): contract + ADRs + adversarial review. Gate: DESIGN APPROVED
3. **Implementation Guide** (Build): TDD, contract-driven, small commits. Gate: criteria tested, contract exact, lint clean
4. **Pre-Merge Quality** (Review gate): review + edge + security. Gate: no Critical/High
5. **Test Pipeline** (Full pyramid). Gate: coverage/acceptance/integration/edges all green
5b. **Bug Resolution** (conditional): when 4/5 find a bug — locate→fix→review→verify (dynamic iteration policy: continue only while converging; soft ceiling 5)
6. **Regression Acceptance** (Nothing broke). Gate: ACCEPTED, no regressions
7. **Release Ops** (Ship safely). Gate: RELEASED, golden signals stable, KPIs on track

**Shared undercurrent**: Change Impact Analysis at every code-touching stage (must-run set / blast radius / risk score).

**SHIP TO PROD** only when all gates pass. **HOLD** otherwise. For partial needs, invoke the specific skill directly.

---

## Skill 19: Postmortem & Tech Debt

**When**: "write a postmortem", "incident retrospective", "5 whys", "track tech debt", "prioritize tech debt", "should we refactor this".

### Part A: Blameless Postmortem
**When**: production incident / bug reached users / regression slipped / near-miss.

1. **Timeline** (factual, no interpretation) → 2. **Impact** → 3. **Root cause** (5 Whys to SYSTEMIC cause, not a person — ❌"dev typo" → ✅"no test caught it") → 4. **Contributing factors** → 5. **What went well** → 6. **Action items** (owned, dated, map to a skill/stage that should have caught it) → 7. **Lessons**

**Blameless**: describe WHAT + WHY system allowed it, never WHO. "Human error" is never root cause. Good action item changes the SYSTEM.

### Part B: Tech Debt Registry
Entry: ID / Location / Type (code/test/design/docs/dependency/architecture) / Severity (Blocks-velocity/Risky/Cosmetic) / Interest (cost if unpaid) / Principal (effort) / Trigger-to-pay / Status.

**Prioritization** (interest × touch-proximity × criticality): ≥7 pay now / 4-6 plan / ≤3 opportunistic. Pay when touching code or blocking feature. Don't pay cosmetic+untouched or rewrite-risk > benefit.

**Anti-patterns**: "refactor everything" sprints / tracking without severity / silent workarounds.

---

## General Project Conventions

- Run tests with: `npm test` / `pytest` / `go test ./...` (adapt to project)
- Do not commit changes without explicit approval.
- Ask before modifying config files.
- Never delete files without approval.
