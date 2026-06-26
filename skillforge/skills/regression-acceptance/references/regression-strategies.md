# Regression Strategies

Deep reference for the Regression Acceptance skill: regression-vs-obsolete decision tree, smoke-test selection, regression suite design, flake handling.

## 1. Regression vs Obsolete-Assertion Decision Tree

When a test fails after a deliberate change:

```
Test fails after change
   │
   ├─ Does the change intend to alter this behavior?
   │     │
   │     ├─ YES (documented in design/ADR)
   │     │     └─ Does the test's assertion match the OLD behavior?
   │     │           ├─ YES → OBSOLETE ASSERTION → update test to new behavior
   │     │           └─ NO  → investigate (test may be asserting something else)
   │     │
   │     ├─ NO (change should not affect this)
   │     │     └─ REAL REGRESSION → reject the change, fix it
   │     │
   │     └─ UNCERTAIN
   │           └─ DEFAULT: treat as real regression → investigate (safety first)
```

### Confirmation questions (before updating any test)
- What behavior does this test assert?
- Did the design/ADR explicitly change that behavior?
- Is the failure the NEW expected outcome, or an accident?
- If I update this test, am I weakening coverage of a real invariant?

**Rule**: if you can't answer "what invariant does this test protect," you don't understand it well enough to change it.

## 2. Smoke-Test Selection Matrix

You can't smoke-test everything. Pick by risk:

| Path characteristic | Smoke priority |
|---------------------|----------------|
| The path that had the bug | P0 — always |
| Critical business flow (payment, auth, checkout) | P0 — always |
| Path directly touched by the change | P0 |
| Path sharing data/config with the change | P1 |
| High-traffic user-facing path | P1 |
| Admin/internal path | P2 |
| Untouched module | skip |

Aim for 5-15 smoke cases — enough to cover the change's surface and crown-jewel flows, not so many that smoke becomes a second full suite.

## 3. Regression Suite Design

### Tiered regression set
- **Tier 1 — Fast unit** (run every change): pure logic tests, <1s each
- **Tier 2 — Integration** (run pre-merge): component interactions, contracts
- **Tier 3 — Smoke/E2E** (run pre-release): critical user paths

Run the tier matching the change's risk (from Change Impact Analysis):
- Low risk change → Tier 1
- Medium → Tier 1 + 2
- High → Tier 1 + 2 + 3

### What belongs in the regression suite
- Tests that caught **past** bugs (they prevent recurrence)
- Tests for critical paths (P0 from Test Strategy)
- Tests for areas with a history of breakage
- Contract tests (they catch breaking changes before consumers do)

### What does NOT belong
- Tests for code with no external impact that's heavily covered elsewhere
- Slow, redundant, or duplicate tests — trim them
- Tests that are inherently flaky (fix or quarantine; don't let them erode trust)

## 4. Flake Handling

A flaky test undermines the whole regression set — green stops meaning "safe."

- **Never tolerate flakiness** — a flaky test is worse than no test (false confidence)
- Reproduce the flake: run the test 50-100× in a loop
- Common flake causes:
  - Shared state between tests → isolate (fresh fixture per test)
  - Timing (`sleep`) → deterministic synchronization (latches, polling with timeout)
  - Real external calls → mock or record/replay
  - Order dependence → each test must be independent
- Until fixed: **quarantine** the test (marked, tracked, must be fixed) — don't delete silently

## 5. Re-Verifying Acceptance Criteria After Change

A behavior change can silently invalidate an acceptance criterion:
- Criterion: "refund within 30 days returns full amount"
- Change: "adjusted refund window to 14 days for new users"
- Now the criterion may not hold for new users

Process:
1. List all acceptance criteria touching the changed code
2. For each, ask: does the change alter the scenario this criterion encodes?
3. If yes → either the criterion needs updating (route to Requirement Analysis) or the change is wrong
4. Re-run the acceptance tests → all green = criteria still hold

## 6. Regression Acceptance Report (full template)

```
### Change Verified
- Bug reproduction case: PASS
- New behavior matches contract: YES
- Edge cases addressed: [list]

### Regression Set
- Must-run (changed-code tests): X/Y green
- Must-update (old-behavior assertions): Z reviewed — [M obsolete-updated, N real-regressions-found]

### Smoke Tests
- Critical paths: [list, pass/fail]

### Acceptance Re-Check
- Previously passing scenarios: all still pass | [N broken]

### Decision
- ACCEPTED | REJECTED — [reason, which stage to loop back to]
```
