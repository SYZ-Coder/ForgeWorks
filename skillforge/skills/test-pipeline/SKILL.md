---
name: Test Pipeline
description: This skill should be used when the user asks to "run full tests", "complete testing", "test pipeline", "test this feature end-to-end", "comprehensive testing", "design and run all tests", or wants a combined strategy-unit-acceptance-integration-edge testing flow for a feature or module.
version: 0.1.0
---

# Test Pipeline

A **combined** pipeline skill that designs and runs the full test pyramid in dependency order. One trigger walks from strategy → unit → acceptance → integration → edge cases.

> **Atomic skills used (do NOT modify them)**: Test Strategy → Acceptance Testing → Integration Testing → Edge Case Hunting

## Why Combined
Testing has a strict dependency: you must **plan the strategy** before writing anything (to avoid gaps), then build **unit** (foundation), then **acceptance** (business), then **integration** (wiring), then **edge cases** (hardening). Running them together ensures each layer builds on the previous one's context, with no coverage gaps between layers.

## Pipeline (ordered, dependent stages)

### Stage 1: Test Strategy
- **Goal**: design the testing approach before writing any test
- **Invoke**: Test Strategy skill
- **Actions**:
  - Classify target (pure/stateful/async/IO)
  - Select test categories (unit/integration/property/edge/error)
  - Assign P0-P3 priorities
  - Set coverage targets (line ≥80%, branch ≥70%)
- **Output**: `strategy` = {categories, priority_matrix, coverage_targets}
- **Gate**: user confirms strategy before generation

### Stage 2: Unit Tests (from strategy's P0/P1)
- **Depends on**: Stage 1's priority matrix
- **Goal**: generate P0/P1 unit tests covering critical paths and error handling
- **Invoke**: Test Strategy's generation guidance + Test Pattern Library
- **Output**: `unit_tests[]` = {file, cases}
- **Run**: execute unit tests, measure coverage

### Stage 3: Acceptance Testing
- **Depends on**: Stage 1's target + Stage 2's unit coverage
- **Goal**: verify business requirements via BDD scenarios
- **Invoke**: Acceptance Testing skill
- **Actions**:
  - Extract acceptance criteria (Given/When/Then)
  - Map user stories and business flows
  - Generate BDD `.feature` files
- **Output**: `acceptance_tests[]` = {feature, scenarios}

### Stage 4: Integration Testing
- **Depends on**: Stage 1's dependencies map + Stage 2/3 coverage
- **Goal**: test multi-component interactions and service wiring
- **Invoke**: Integration Testing skill
- **Actions**:
  - Decide dependency strategy (real/mock/fake per dependency type)
  - Write contract tests (Consumer-Driven Contracts)
  - Run with testcontainers/compose for real dependencies
- **Output**: `integration_tests[]` = {suite, contract_files}

### Stage 5: Edge Case Hunting
- **Depends on**: all prior stages (find what's still missing)
- **Goal**: hunt for boundary/exception gaps not covered
- **Invoke**: Edge Case Hunting skill
- **Focus**: numeric/string/concurrency/state/environment edges
- **Output**: `edge_gaps[]` + `additional_tests[]`

## Quality Gate (done decision)
Pipeline complete when ALL pass:
- Strategy confirmed (Stage 1)
- Unit coverage meets target (Stage 2)
- Acceptance scenarios pass (Stage 3)
- Integration tests green, contracts verified (Stage 4)
- Edge gaps either tested or documented as accepted (Stage 5)

## Output Format
```
## Test Pipeline Report
### Stage 1 — Strategy: [confirmed, targets set]
### Stage 2 — Unit: [N cases, X% line / Y% branch]
### Stage 3 — Acceptance: [M scenarios, P pass]
### Stage 4 — Integration: [K suites, contracts OK]
### Stage 5 — Edge: [L gaps found, J tested]
### Gate: [COMPLETE | INCOMPLETE — missing stages]

### Metrics
- gate: COMPLETE|INCOMPLETE
- unit_cases: N
- unit_coverage_line: X%
- unit_coverage_branch: Y%
- acceptance_pass: M / total
- integration_suites_green: K
- edge_gaps: L
- edge_gaps_tested: J
```

Append the `### Metrics` block to `skillforge/METRICS.md` to track coverage and acceptance-pass trends over time.

## Notes
- Stage 1 must run first — never skip strategy
- Stages 2-5 build on Stage 1's targets
- If a stage fails its gate, fix before advancing (don't skip ahead)
- For pure functions, Stage 4 may be N/A — document that explicitly
