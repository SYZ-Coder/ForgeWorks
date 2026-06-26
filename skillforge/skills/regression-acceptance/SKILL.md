---
name: Regression Acceptance
description: This skill should be used when the user asks to "verify the fix", "regression test", "did this break anything", "confirm no regression", "re-accept after change", "smoke test after change", "make sure nothing else broke", "post-fix verification", or needs to validate that a bug fix or feature change didn't break existing behavior, and that acceptance criteria still hold.
version: 0.1.0
---

# Regression Acceptance Skill

The closed-loop verification **after** a change (bug fix or feature modification): confirm the change works AND nothing else broke AND acceptance criteria still hold. Distinct from first-time Acceptance Testing (which validates new behavior) — this validates that **existing behavior survived the change**. Eliminates "the fix worked but broke three other things."

## Core Principle: Change Must Not Regress What Already Worked

A fix that introduces a regression is not a fix — it's a relocated bug. So this skill verifies on **three axes simultaneously**: the change itself (did the fix work?), the blast radius (did anything else break?), and the acceptance criteria (do the original requirements still hold?).

## Methodology

### Step 1: Define What "Done" Means Here (carry-forward)
Pull from the prior stages:
- The **fix/change** itself (from Bug Resolution or Implementation Guide)
- The **acceptance criteria** (from Requirement Analysis — must still pass)
- The **change impact / blast radius** (from Change Impact Analysis — defines what to re-test)
- If impact analysis wasn't done → run Change Impact Analysis first (don't guess the regression set)

### Step 2: Verify the Change Itself (the fix worked)
- The reproduction case for the bug now passes
- The new behavior matches the design contract
- Edge cases from Bug Hunting's root-cause analysis are all addressed

### Step 3: Run the Must-Run Regression Set (blast radius)
From Change Impact Analysis:
- **Must-run tests**: every test exercising the changed code → run, all green
- **Must-update tests**: tests that asserted the OLD (now-changed) behavior
  - For each failure here: **decide** — did this test assert obsolete behavior (update it) or catch a real regression (the change is wrong)?
  - This distinction is the crux — never blindly delete a failing test

### Step 4: Smoke Test Critical Paths
Even when unit/integration tests pass, run a **manual smoke** of the highest-risk user-facing paths:
- The path that had the bug (regression of the regression)
- Critical business flows (login, checkout, payment — whatever the project's crown jewels are)
- The integration points the change touches (see Integration Testing)

### Step 5: Re-Verify Acceptance Criteria
- Re-run the acceptance tests from Requirement Analysis / Acceptance Testing
- The change must not have broken any **previously passing** acceptance scenario
- If a scenario now fails → either the change is wrong, or the acceptance criteria need updating (route back to Requirement Analysis)

### Step 6: Regression Decision
- All three axes green → change ACCEPTED, ready to merge/release
- Any axis fails → change REJECTED, loop back (to Bug Resolution fix stage, or Implementation)

## Distinguishing Real Regression from Obsolete-Assertion (the key skill)
When a test fails after a deliberate behavior change:
- **Obsolete assertion** (update the test): the test encoded the OLD behavior that was intentionally changed. Confirm via: does the test's assertion match the OLD expected output documented in the change's ADR/design? If yes → update test to new behavior.
- **Real regression** (the change is wrong): the test asserts a behavior that should NOT have changed. The change accidentally broke unrelated behavior. → reject the change.
- **Uncertain**: never assume "test is wrong." When unclear, treat as real regression and investigate — default to safety.

## Output Format
```
## Regression Acceptance
### Change Verified: [fix works, edge cases addressed]
### Regression Set: [must-run: X/Y green; must-update: Z tests reviewed]
### Smoke Tests: [critical paths: pass/fail]
### Acceptance Re-Check: [all prior scenarios still pass | N broken]
### Decision: [ACCEPTED — ready to merge | REJECTED — loop back, reason]
```

## Gate
Merge/release allowed **only when**: change verified + must-run set green + smoke pass + no previously-passing acceptance scenario broken.

## Integration Points
- **Bug Resolution Stage 4**: this skill IS the verification stage's regression half
- **Pre-Merge Quality**: regression acceptance is the evidence the quality gate needs
- **Change Impact Analysis**: provides the must-run/must-update sets this skill consumes

## Pitfalls
- ❌ Treating any failing test after a change as "the test is wrong" — that's how real regressions ship
- ❌ Skipping smoke tests because "unit tests pass" — integration and user-path bugs hide between layers
- ❌ Not re-running acceptance criteria — the original requirements silently stop holding
- ❌ No impact analysis → regression set is guessed → coverage gaps

## Resources

For the regression-vs-obsolete decision tree, smoke-test selection matrix, and regression suite design, consult **`references/regression-strategies.md`**.
For running the regression set, use **`scripts/run-regression.sh`**.
