---
name: Feature Release Pipeline
description: This skill should be used when the user asks to "release a feature", "ship this feature", "feature launch", "go-live checklist", "pre-release checks", "deliver this feature end-to-end", or wants a combined release pipeline covering review, unit testing, acceptance, integration, edge cases, and security for a feature ready to ship.
version: 0.1.0
---

# Feature Release Pipeline

A **combined** pipeline skill that walks a feature from development-complete to production-ready in one trigger: review → unit → acceptance → integration → edge cases → security. The complete go-live checklist.

> **Atomic skills used (do NOT modify them)**: Code Review Checklist → Test Strategy → Acceptance Testing → Integration Testing → Edge Case Hunting → Security Patterns

## Why Combined
A feature is only "shippable" when it passes the full quality pyramid AND security. Each stage catches a different class of issue that others miss — skipping any risks production incidents. This pipeline runs them in dependency order with shared context (the feature's risk surface), so you get a single go/no-go answer instead of six disconnected reports.

## Pipeline (ordered, dependent stages)

### Stage 1: Code Review Checklist
- **Goal**: find high-confidence (≥80) issues in the feature's code
- **Invoke**: Code Review Checklist skill
- **Focus**: correctness, null handling, logic, races, DRY, conventions, test coverage of new behavior
- **Output**: `review_findings[]`
- **Gate**: resolve Critical before advancing

### Stage 2: Test Strategy — Unit Tests
- **Depends on**: Stage 1's coverage gaps
- **Goal**: design strategy + generate P0/P1 unit tests
- **Invoke**: Test Strategy skill
- **Actions**: classify target, select categories, set coverage targets, generate + run unit tests
- **Output**: `unit_coverage` = {tests, line%, branch%}
- **Gate**: line ≥80%, branch ≥70% for P0/P1

### Stage 3: Acceptance Testing
- **Depends on**: feature requirements + Stage 2 coverage
- **Goal**: verify business requirements are met
- **Invoke**: Acceptance Testing skill
- **Actions**: extract acceptance criteria (Given/When/Then), map user stories, generate BDD
- **Output**: `acceptance` = {scenarios, pass}
- **Gate**: all acceptance scenarios pass

### Stage 4: Integration Testing
- **Depends on**: feature's external dependencies + Stage 2/3
- **Goal**: test service/component wiring
- **Invoke**: Integration Testing skill
- **Actions**: decide dependency strategy, write contract tests, run with real deps
- **Output**: `integration` = {suites, contracts}
- **Gate**: integration green, contracts verified

### Stage 5: Edge Case Hunting
- **Depends on**: all prior stages (what's still missing)
- **Goal**: hunt boundary/exception gaps
- **Invoke**: Edge Case Hunting skill
- **Output**: `edge_gaps[]` + tests for P0 gaps
- **Gate**: P0 edge cases tested

### Stage 6: Security Patterns
- **Depends on**: feature's input boundaries + all prior stages
- **Goal**: scan for vulnerabilities (the change touches user input? auth? money?)
- **Invoke**: Security Patterns skill
- **Actions**: 9 pattern pre-filters + OWASP classes
- **Output**: `security_findings[]`
- **Gate**: no Critical/High security findings

## Go/No-Go Decision (release)
**SHIP** only if ALL gates pass:
- Stage 1: no open Critical review issues
- Stage 2: unit coverage meets target
- Stage 3: acceptance scenarios pass
- Stage 4: integration green, contracts OK
- Stage 5: P0 edge cases covered
- Stage 6: no Critical/High security findings

**HOLD** if any gate fails — report which stage blocked and what's needed.

## Output Format
```
## Feature Release Report
### Stage 1 — Review:      [clean | N critical]
### Stage 2 — Unit:        [X% line / Y% branch]
### Stage 3 — Acceptance:  [M scenarios pass]
### Stage 4 — Integration: [K suites green]
### Stage 5 — Edge:        [L gaps, P0 covered]
### Stage 6 — Security:    [clean | N findings]
### Decision: [SHIP ✅ | HOLD ❌ — blocked stages]

### Metrics
- gate: SHIP|HOLD
- findings_total: <review+edge+security>
- findings_critical: N
- unit_coverage_line: X%
- unit_coverage_branch: Y%
- acceptance_pass: M / total
- integration_suites_green: K
- edge_gaps: L
- blocked_stage: <which|none>
```

Append the `### Metrics` block to `skillforge/METRICS.md` to track ship-rate, coverage, and which stage most often blocks releases.

## Notes
- Run on the feature's full change scope (all commits in the feature branch)
- Stages run in order; a stage's gate failure should be fixed before advancing
- For small features, some stages may be N/A — document explicitly (e.g., "Stage 4 N/A: no external dependencies")
- This pipeline is the superset — for just-pre-merge use the lighter Pre-Merge Quality Pipeline
