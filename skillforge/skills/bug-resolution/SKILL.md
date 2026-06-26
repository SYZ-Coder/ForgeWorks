---
name: Bug Resolution Pipeline
description: This skill should be used when the user asks to "fix this bug completely", "bug resolution", "debug and fix", "root cause and fix", "investigate and resolve", "end-to-end bug fix", or wants a combined locate-fix-review-verify closed loop for a bug rather than just patching symptoms.
version: 0.1.0
---

# Bug Resolution Pipeline

A **combined** pipeline skill that resolves a bug end-to-end in a closed loop: locate root cause → fix → review the fix → verify. Eliminates "patch the symptom and move on."

> **Atomic skills used (do NOT modify them)**: Bug Hunting → (fix) → Code Review Checklist → Test Strategy

## Why Combined
A bug is only truly "resolved" when the root cause is fixed AND the fix is verified AND it introduces no regression. Patching symptoms (Step fix only) guarantees recurrence. This pipeline forces the full closed loop: locate → fix → review → verify, with carry-forward of root cause and edge cases so the fix addresses all triggers.

## Pipeline (ordered, dependent stages)

### Stage 1: Bug Hunting — Locate Root Cause
- **Goal**: reproduce, trace, find root cause with confidence ≥80
- **Invoke**: Bug Hunting skill
- **Actions**:
  - Reproduce (exact error + conditions)
  - Trace reverse call chain + data flow
  - Root cause analysis (what invariant is broken?)
  - **Find ALL edge cases and hidden triggers** (not just the reported one)
- **Output**: `analysis` = {error_point, call_chain, root_cause, confidence, edge_cases[], fix_strategy}
- **Gate**: confidence ≥80 before fixing; if <80, gather more evidence

### Stage 2: Fix Root Cause (minimal, targeted)
- **Depends on**: Stage 1's root cause + edge cases
- **Goal**: apply minimal root-cause fix addressing ALL triggers
- **Invoke**: Bug Hunting's fix methodology (5-step, Step 4)
- **Rules**:
  - Fix the root cause, NOT the symptom
  - Address ALL edge cases from Stage 1
  - Keep it minimal — no refactoring creep
  - Work in isolated scope (worktree if concurrent changes exist)
- **Output**: `patch` = {files_changed, diff, edge_cases_addressed[]}

### Stage 3: Code Review Checklist — Review the Fix
- **Depends on**: Stage 2's patch
- **Goal**: ensure the fix introduces no new issue
- **Invoke**: Code Review Checklist skill
- **Focus**: review the DIFF of the fix (not the whole file)
  - Does the fix break existing behavior?
  - Are there edge cases the fix missed?
  - Is the fix minimal and correct?
- **Output**: `review_findings[]` = {severity, file:line, issue}
- **Gate**: no Critical review findings before verifying

### Stage 4: Test Strategy — Verify + Regression
- **Depends on**: Stage 1's edge cases + Stage 2's patch
- **Goal**: verify the fix works AND check for regressions
- **Invoke**: Test Strategy skill
- **Actions**:
  - Run existing tests relevant to the fix
  - Add tests for the bug's reproduction case
  - Add tests for ALL edge cases from Stage 1
  - Run regression check (dependents of changed code)
- **Output**: `verification` = {tests_run, pass/fail, new_tests_added, regressions_found}
- **Gate**: all tests pass, no regressions

## Closed-Loop Decision
Bug RESOLVED only when ALL gates pass:
- Stage 1: confidence ≥80 (root cause found)
- Stage 2: patch addresses all edge cases
- Stage 3: no Critical review findings
- Stage 4: tests pass, no regressions

If any gate fails, **loop back** to the appropriate stage (e.g., review finds new issue → back to fix; verify fails → back to fix).

## Iteration Policy (dynamic, not a hard cap)
Replaces the old hard "3 iterations" cap. Whether to keep looping is decided per-iteration from three signals:

1. **Root-cause confidence trajectory** (Stage 1): is confidence rising toward ≥80 across iterations?
   - Rising + converging → keep going (the bug is yielding)
   - Stuck flat or dropping → stop, escalate (the approach is wrong, not the iteration count)
2. **Regression convergence** (Stage 4): are regressions shrinking each iteration?
   - Shrinking → keep going
   - New regressions appearing each round → stop (the fix is fighting itself; design is likely wrong)
3. **Critical-findings trend** (Stage 3): any NEW Critical introduced by the fix?
   - Fix introduces a new Critical → that's a signal the fix is wrong, not that you need more iterations

### Decision rules
| Signal pattern | Action |
|----------------|--------|
| Confidence rising + regressions shrinking + no new Critical | **Continue** (bug is yielding) |
| Confidence ≥80 + clean review + tests green | **RESOLVED** (exit loop) |
| Confidence stuck <80 after 2 iterations | **STOP** — gather more evidence or escalate; more fixing won't help |
| New Critical each iteration (fix creates new problems) | **STOP** — wrong approach; route back to Design/Bug Hunting root-cause, don't keep patching |
| Regressions not shrinking across 2 iterations | **STOP** — the fix is fighting itself; escalate |

### Guardrails
- **Soft ceiling: 5 iterations** — a true backstop for runaway loops. If you reach 5 without RESOLVED, escalate to human regardless of trends (you're in a local minimum).
- **Escalate ≠ fail** — stopping means "this needs a different approach or human eyes", not "give up". Report which signal triggered the stop and what to revisit.
- The dynamic policy lets a 1-iteration simple bug exit fast (RESOLVED after Stage 4 green), while a genuinely hard bug can run longer — as long as it's *converging*.

## Output Format
```
## Bug Resolution Report
### Stage 1 — Root Cause: [confidence X/100, N edge cases, trajectory: rising|flat|dropping]
### Stage 2 — Fix: [M files, addresses N edge cases]
### Stage 3 — Review: [clean | K findings (new Criticals this iter: C)]
### Stage 4 — Verify: [P tests, no regressions | Q regressions (trend: shrinking|growing)]
### Iterations: [N run, signal: confidence-trajectory + regression-trend]
### Outcome: [RESOLVED | NEEDS MORE WORK — stage to revisit | ESCALATED — reason + signal]

### Metrics
- gate: RESOLVED|NEEDS_MORE_WORK|ESCALATED
- iterations: N
- confidence_final: X/100
- confidence_trajectory: rising|flat|dropping
- regressions_found: N
- regression_trend: shrinking|growing|none
- new_criticals_introduced: N
```

Append the `### Metrics` block to `skillforge/METRICS.md` to track whether bugs are converging faster (fewer iterations) over time.

## Notes
- Never skip Stage 1 (locate) — fixing without root cause = symptom patch
- Stage 3 reviews the fix DIFF specifically, not unrelated code
- If confidence <80 at Stage 1, do not proceed — gather more evidence first
- The dynamic iteration policy (signals + 5-iteration soft ceiling) replaces the old hard 3-cap: converging bugs run as long as needed, non-converging ones stop early and escalate
