---
name: SDLC Orchestrator
description: This skill should be used when the user asks to "take this from requirement to production", "full lifecycle", "end to end", "walk the whole SDLC", "ship this feature completely", "from spec to prod", "run the whole pipeline", "I have a requirement, build and ship it", or wants a single trigger to walk a feature all the way from requirement analysis through design, implementation, review, testing, regression, and release — the master orchestrator over all other skills.
version: 0.1.0
---

# SDLC Orchestrator Skill

A **combined** master pipeline that walks a feature from raw requirement all the way to production release in one trigger. The superset of every other pipeline — starts where Requirement Analysis starts, ends where Release Ops ends. One trigger, one SHIP-TO-PROD answer, no manual stage-hopping.

> **Skills orchestrated (do NOT modify them)**: Requirement Analysis → Design & API Design → Implementation Guide → Pre-Merge Quality → Test Pipeline → Bug Resolution (if issues) → Regression Acceptance → Release Ops. Change Impact Analysis runs as a shared undercurrent at every stage that touches code.

## Why Combined
A feature only truly ships when it survives the **entire** chain: right requirement → right design → right implementation → clean review → full tests → no regressions → safe release. Each stage gates the next, and context (acceptance criteria, contract, impact scope) carries forward so no stage re-derives what an earlier stage settled. This orchestrator encodes that chain so you get one go/no-go answer instead of eight disconnected reports.

## Pipeline (ordered, dependent stages)

### Stage 1: Requirement Analysis — What & Why
- **Goal**: decompose requirement, surface ambiguity, acceptance criteria upfront
- **Invoke**: Requirement Analysis skill
- **Output**: stories, clarification backlog, acceptance criteria (Given/When/Then), impact scope, DoD
- **Gate**: all critical clarifications resolved, acceptance criteria written

### Stage 2: Design & API Design — How
- **Depends on**: Stage 1 acceptance criteria + impact scope
- **Goal**: contract-first API + data model + ADRs + adversarial design review
- **Invoke**: Design & API Design skill
- **Output**: API contract, data model, ADRs, design review verdict
- **Gate**: DESIGN APPROVED, contract satisfies all acceptance criteria

### Stage 3: Implementation Guide — Build
- **Depends on**: Stage 2 contract + Stage 1 acceptance criteria
- **Goal**: TDD red-green-refactor, implement to contract, small commits
- **Invoke**: Implementation Guide skill
- **Output**: implemented code + tests + self-check green
- **Gate**: every acceptance criterion has a passing test, contract exact, lint clean

### Stage 4: Pre-Merge Quality — Review Gate
- **Depends on**: Stage 3 implementation
- **Goal**: review diff → edge hunt → security scan
- **Invoke**: Pre-Merge Quality Pipeline skill
- **Output**: review findings, edge gaps, security findings
- **Gate**: no Critical issues, no High security findings, P0 edges covered

### Stage 5: Test Pipeline — Full Test Pyramid
- **Depends on**: Stage 3/4 coverage
- **Goal**: strategy → unit → acceptance → integration → edge
- **Invoke**: Test Pipeline skill
- **Output**: coverage %, acceptance scenarios, integration suites, edge tests
- **Gate**: unit coverage met, acceptance pass, integration green, edges covered

### Stage 5b: Bug Resolution (conditional, loop)
- **Triggers**: Stage 4/5 finds a bug, or any gate fails on a defect
- **Goal**: locate → fix → review fix → verify (closed loop)
- **Invoke**: Bug Resolution Pipeline skill
- **Loop**: per Bug Resolution's dynamic iteration policy (continue only while converging; soft ceiling 5); on resolve, return to the stage that found it

### Stage 6: Regression Acceptance — Nothing Broke
- **Depends on**: Stage 3-5 changes + Change Impact Analysis must-run set
- **Goal**: verify change works + blast radius clean + acceptance criteria still hold
- **Invoke**: Regression Acceptance skill
- **Output**: regression verdict (must-run green, smoke pass, acceptance re-check)
- **Gate**: ACCEPTED — no regressions, prior acceptance scenarios still pass

### Stage 7: Release Ops — Ship Safely
- **Depends on**: Stage 1-6 all gated green
- **Goal**: staged rollout + monitoring + post-deploy health + rollback plan
- **Invoke**: Release Ops skill
- **Output**: rollback plan, rollout stages, post-deploy health, outcome
- **Gate**: RELEASED — rollout complete, golden signals stable, KPIs on track

## Shared Undercurrent: Change Impact Analysis
At every stage touching code (3, 4, 5, 6, 7), Change Impact Analysis provides:
- The must-run test set (Stage 4/5/6)
- The blast radius (Stage 6 regression scope)
- The consumers-to-notify + risk score (Stage 7 rollout sizing)
Run it once after Stage 3 (first code change) and refresh as scope grows.

## Ship-to-Prod Decision
**SHIP TO PROD** only when ALL stages pass their gates:
- Requirement: clarified, acceptance criteria written
- Design: approved, contract complete
- Implementation: TDD, contract exact, self-check green
- Pre-Merge: no Critical/High issues
- Test Pipeline: coverage + acceptance + integration + edge all green
- Regression: ACCEPTED, no regressions
- Release Ops: released, healthy, KPIs on track

**HOLD** if any gate fails — report which stage blocked and what's needed.

## Output Format
```
## SDLC Orchestrator — Feature: <name>
### Stage 1 — Requirement: [clarified, N acceptance criteria]
### Stage 2 — Design:      [APPROVED, contract + N ADRs]
### Stage 3 — Implementation: [TDD, tests green, lint clean]
### Stage 4 — Pre-Merge:   [clean | N critical — BLOCKED]
### Stage 5 — Test Pipeline: [X% line, acceptance pass, integration green]
### Stage 5b — Bug Resolution: [N bugs resolved | none]
### Stage 6 — Regression:  [ACCEPTED | REJECTED]
### Stage 7 — Release Ops: [RELEASED ✅ | ROLLED BACK]
### Decision: [SHIP TO PROD ✅ | HOLD ❌ — blocked stage + reason]

### Metrics (aggregated across stages)
- gate: SHIP_TO_PROD|HOLD
- acceptance_criteria: N
- adrs: N
- pre_merge_findings_critical: N
- unit_coverage_line: X%
- acceptance_pass: M / total
- integration_suites_green: K
- bugs_resolved: N
- bug_resolution_iterations_total: N
- regressions_found: N
- release_outcome: RELEASED|ROLLED_BACK
- blocked_stage: <which|none>
```

Append the `### Metrics` block to `skillforge/METRICS.md` to track end-to-end ship-rate, where the pipeline most often blocks, and whether iteration counts are falling over time.

## Notes
- This is the superset — for a partial need, invoke the specific skill directly (e.g., just-pre-merge use Pre-Merge Quality)
- Stages run in order; a gate failure should be resolved before advancing
- For small changes, some stages may be N/A — document explicitly (e.g., "Stage 2 N/A: config-only change")
- Change Impact Analysis runs as context, not a numbered stage — invoke it as needed
- Bug Resolution (5b) is conditional — only when defects surface

## Resources

For the full orchestration flow, stage handoff contracts, and skip/N/A decision rules, consult **`references/orchestration-flow.md`**.
For printing the pipeline as a tracked checklist, use **`scripts/pipeline-checklist.sh`**.
