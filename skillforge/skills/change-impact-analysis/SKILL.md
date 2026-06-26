---
name: Change Impact Analysis
description: This skill should be used when the user asks to "what will this change affect", "impact analysis", "regression risk", "what depends on this", "blast radius", "downstream impact", "what tests to run after this change", "breaking change risk", "before I change this", or needs to assess what a code change touches, which consumers/tests/docs are affected, and what regression risk it introduces.
version: 0.1.0
---

# Change Impact Analysis Skill

Assess the **blast radius** of a code change **before/after** making it: which callers, dependencies, tests, data, configs, and docs are affected, and what regression risk it introduces. Reusable across the whole SDLC — feeds Pre-Merge Quality, Test Pipeline, Regression Acceptance, and Release Ops. Prevents "I changed one function and three services broke in prod."

## Core Principle: Change Is a Graph, Not a Diff

A diff shows what lines changed. But a change propagates along a **dependency graph** — callers of changed code, readers of changed data, consumers of changed contracts. This skill traces that graph so you know what to re-test and whom to notify, instead of discovering breakage in production.

## Methodology

### Step 1: Define the Change Surface
- What symbols/functions/types/endpoints are changing? (added / removed / modified signature / modified behavior)
- Classify the change kind:
  - **Additive** (new endpoint, new optional field) — low risk, usually non-breaking
  - **Modifying signature** (param added/removed, type changed) — breaking, high risk
  - **Modifying behavior** (same signature, different result) — silent breakage, highest risk
  - **Removing** (deleted symbol/field/endpoint) — breaking, must check all consumers
- The change kind sets the baseline risk level

### Step 2: Trace the Dependency Graph (blast radius)
For each changed symbol, find:
- **Direct callers**: who invokes this function/endpoint? (grep the codebase)
- **Transitive callers**: who calls the direct callers? (the blast radius can be deep)
- **Data consumers**: who reads the data/schema this change touches?
- **Contract consumers**: downstream services/clients that depend on the changed interface
- **External consumers**: other repos, mobile clients, third-party integrations (often invisible — flag unknowns)

### Step 3: Test Impact
- Which existing tests exercise the changed code? (must run these — regression)
- Which tests assert the **old** behavior that's now changing? (these will break intentionally — update, don't just delete)
- Which edge cases from Edge Case Hunting are now newly reachable?
- Output: a **must-run test set** + a **must-update test set**

### Step 4: Data & Config Impact
- Schema/migration involved? backward compatible? rollback path?
- Config changes (feature flags, env vars, thresholds)?
- Data backfill needed? can it run without downtime?

### Step 5: Documentation & Contract Impact
- API docs / OpenAPI need updating?
- Changelog entry needed (user-facing)?
- Consumers to notify (deprecation notices)?
- Monitoring/alerting to add or adjust?

### Step 6: Risk Score & Gate
Assess regression risk 0-100 based on: blast radius depth, number of consumers, whether change is behavior-modifying (silent), whether tests cover the changed paths.

## Output Format
```
## Change Impact Analysis
### Change Surface: [symbols + change kind + baseline risk]
### Blast Radius: [N direct callers, M transitive, K data/contract consumers]
### Test Impact: [must-run set, must-update set, newly reachable edges]
### Data/Config: [migration? feature flag? backfill?]
### Docs/Notify: [api docs, changelog, consumers to notify]
### Regression Risk: [score/100 — Low/Medium/High]
### Recommendation: [PROCEED | PROCEED WITH FULL REGRESSION | HOLD — missing coverage]
```

## Integration Points (where this feeds)
- **Pre-Merge Quality**: the must-run test set defines what the quality gate exercises
- **Test Pipeline**: blast radius drives which layers need re-running
- **Regression Acceptance**: this skill's output IS the regression acceptance scope
- **Release Ops**: consumers-to-notify + risk score drive the release checklist
- **Bug Resolution Stage 4**: reuse this for "what regressions to check"

## Pitfalls
- ❌ Treating a diff as the change — the diff is local; the impact is graph-wide
- ❌ Ignoring behavior-modifying changes (same signature, new result) — these break silently
- ❌ Forgetting external/invisible consumers (other repos, clients) — flag unknowns explicitly
- ❌ Deleting tests that fail after a behavior change without confirming they asserted the OLD (now-obsolete) behavior — distinguish "test is wrong now" from "test caught a real regression"

## Resources

For impact-category matrices, breaking-change taxonomy, and risk-scoring rubrics, consult **`references/impact-categories.md`**.
For automated tracing of callers and dependents across the codebase, use **`scripts/trace-impact.sh <symbol> [dir] [--depth N]`**.
- Default (depth 1): direct callers only — fast, use for most changes
- `--depth 2`: also traces **transitive callers** (callers of the layer-1 files). Use when changing a low-level/shared symbol whose blast radius is deep — a one-layer trace will miss the chained breakage. Layer 2 is derived from module basenames, so review for false positives.
