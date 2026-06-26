# Change Impact Categories

Deep reference for the Change Impact Analysis skill: change-kind taxonomy, blast-radius matrices, breaking-change rules, risk-scoring rubric.

## 1. Change-Kind Taxonomy (baseline risk)

| Kind | Example | Baseline Risk | Default Action |
|------|---------|---------------|----------------|
| Additive (non-breaking) | new endpoint, new optional field, new overload | Low | proceed, light regression |
| Signature-extended (compatible) | add optional param with default | Low-Medium | verify defaults |
| Signature-modified (breaking) | rename/remove param, change type | High | all callers must update |
| Behavior-modified (silent) | same signature, different result | **Highest** | full regression — silent breakage |
| Removal (breaking) | delete symbol/field/endpoint | High | find every consumer first |
| Internal refactor | private impl, no contract change | Low | unit tests suffice |

**Behavior-modified is the most dangerous** — compilers/linters won't catch it; only tests and consumers will.

## 2. Blast-Radius Matrix

For each changed thing, trace these consumers:

### Code-level
- Direct callers (grep)
- Transitive callers (callers of callers)
- Implementations of an interface (if changing a contract/interface)
- Overrides / subclasses

### Contract-level
- Downstream services calling this endpoint
- Mobile/web clients consuming this API
- Other repos (search across org if possible)
- Third-party integrations (often undocumented — flag as "unknown consumer risk")

### Data-level
- Readers of a changed column/schema
- Jobs/pipelines that read this data
- Caches that mirror this data (invalidation needed?)
- Reports/dashboards built on this data

### Config-level
- Feature flags toggling this code path
- Env vars / thresholds this code reads
- Defaults that consumers may assume

## 3. Breaking-Change Rules (must-check)

A change is **breaking** if it:
- Removes a field/endpoint/parameter that consumers may use
- Changes the **type** of a field (narrowing: string→int; widening usually safe)
- Changes the **semantics** of a field (same name, new meaning)
- Changes status codes for existing scenarios
- Changes ordering guarantees consumers may rely on
- Changes idempotency behavior
- Tightens validation (rejects inputs previously accepted)

A change is **non-breaking** if it:
- Adds an optional field with a safe default
- Adds a new endpoint
- Loosens validation
- Adds new response fields (consumers ignore unknown fields)

**Rule**: when in doubt, treat as breaking and version it.

## 4. Test-Impact Decision Rules

- Changed symbol has unit tests → those tests are the **must-run** set
- Tests asserting the OLD behavior (for behavior-modified changes) → these **must-update** set
  - Verify each failing test asserts the obsolete behavior before updating
  - If a failing test asserts the NEW desired behavior → that's a real regression, don't update
- Changed contract → integration/contract tests are must-run
- Changed data schema → migration tests + data-dependent tests are must-run
- Changed shared util → broad must-run (high blast radius)

## 5. Risk Scoring Rubric (0-100)

Score each dimension, sum (cap at 100):

| Dimension | 0 | 25 | 50 | 75 |
|-----------|---|----|----|----|
| Blast radius depth | self only | 1 caller | 2-3 callers | 4+ / cross-service |
| Consumer count | 1 | 2-3 | 4-10 | 10+ / external unknown |
| Change kind | additive | refactor | signature-mod | behavior-mod / removal |
| Test coverage of changed paths | full | partial | sparse | none |
| Data/migration involved | no | config only | backward-compat migration | breaking migration |

Risk band:
- **0-25 Low**: proceed, run must-run unit tests
- **26-50 Medium**: proceed with must-run + must-update tests
- **51-75 High**: full regression + notify consumers + staged release
- **76-100 Critical**: hold until coverage added, consider feature-flag rollout

## 6. Expand-then-Contract for Breaking Changes

When a change MUST be breaking:
1. **Expand**: deploy code supporting both old and new (old deprecated)
2. **Migrate**: update all consumers to the new path/field
3. **Verify**: no consumer references the old path
4. **Contract**: remove the old path in a later release

This converts a breaking change into two non-breaking releases.
