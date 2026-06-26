---
name: Implementation Guide
description: This skill should be used when the user asks to "implement this feature", "write the code", "TDD", "red green refactor", "code this up", "follow the design", "implement the API contract", "scaffold the module", "small steps", "make it pass", or mentions implementation, coding, TDD loop, or building from a design/contract.
version: 0.1.0
---

# Implementation Guide Skill

Bridge between Design and Review: implement code in small, verified steps using the TDD red-green-refactor loop, carrying forward the design contract and acceptance criteria. Goal: when code reaches review, it already has tests and follows the contract — no "implement then bolt on tests later." Sits between Design & API Design (the "how") and Code Review Checklist.

## Core Principle: Small Steps, Verified Each Step

The biggest implementation risk is writing a large chunk then discovering it diverges from the design or breaks something. So: **write a failing test, make it pass, refactor — repeat**. Each step is small enough to verify in seconds, and the design contract is the constant reference.

## Methodology

### Step 0: Carry Forward (from Design & Requirement Analysis)
Before writing any code, confirm you have:
- The **API contract** from Design & API Design (endpoints, schemas, error catalog)
- The **acceptance criteria** from Requirement Analysis (Given/When/Then)
- The **impact scope** (what existing code this touches)
- If any is missing → stop, go back to those skills (don't implement against a guessed design)

### Step 1: TDD Red-Green-Refactor Loop
For each unit of behavior:
1. **Red**: write a failing test that encodes ONE acceptance criterion / behavior
   - Test describes the **desired behavior**, not the implementation
   - If you can't write the test, the design is unclear — go back
2. **Green**: write the minimum code to make the test pass
   - Minimal, ugly is fine — don't optimize yet
   - Don't add behavior not required by the test (YAGNI)
3. **Refactor**: improve structure without changing behavior
   - Tests must stay green throughout
   - Remove duplication, clarify names, extract — but no new behavior

### Step 2: Contract-Driven Implementation
- Implement exactly to the **API contract** from Design — no extra fields, no missing fields
- Every error case in the error catalog → an implementation path + a test
- If implementation reveals the contract was wrong → go back to Design, update the ADR; don't silently diverge

### Step 3: Small Commits
- Commit at green points (one behavior = one commit)
- Use **Conventional Commits**: `feat:`, `fix:`, `refactor:`, `test:`, `docs:`, `chore:`
- Each commit should be revertable in isolation
- Avoid "and also" commits (one logical change per commit)

### Step 4: Isolate Concurrent Work
- If multiple changes coexist, use a **worktree** to isolate this implementation
- Don't mix unrelated changes in the same branch

### Step 5: Align to Project Conventions
- Match existing code style (check CLAUDE.md / linting config / existing patterns)
- Naming, file organization, error handling style — follow what's there, don't invent
- If the project has a convention, use it; if not, ask before inventing one

### Step 6: Pre-Review Self-Check
Before handing to Code Review:
- All acceptance criteria have passing tests
- No `TODO`/`FIXME` left without a tracked follow-up
- No commented-out code, no debug logging left in
- Linting / type-check passes
- You've run the Change Impact Analysis must-run test set

## Pitfalls
- ❌ Writing implementation first, tests "later" — "later" never comes; bugs slip through
- ❌ Big-bang implementation — unverifiable, hard to review, hard to revert
- ❌ Implementing beyond the contract ("while I'm here, let me also…") — scope creep, YAGNI violation
- ❌ Tests coupled to implementation (testing private internals) — brittle, breaks on refactor
- ❌ Silent divergence from the design contract — update the design, don't drift

## Output Format
```
## Implementation Guide
### Carried Forward: [contract + acceptance criteria + impact scope confirmed]
### TDD Loop: [N red-green-refactor cycles, each behavior tested]
### Commits: [conventional-commit list, each revertable]
### Self-Check: [criteria met, lint pass, must-run tests green]
### Gate: [READY FOR REVIEW | BLOCKED — missing contract/coverage]
```

## Gate
Proceed to Code Review **only when**: every acceptance criterion has a passing test, contract implemented exactly, lint/type-check clean, must-run test set green.

## Notes
- This skill implements **to** the design — it doesn't design. If the design is wrong, go back to Design & API Design
- TDD is not optional here; the value is the test-first ordering, not the test count
- For pure refactor work, the loop is: keep tests green → refactor → verify still green

## Resources

For TDD patterns by code-type, conventional-commit reference, and self-check checklists, consult **`references/implementation-patterns.md`**.
For running the project's test suite before review, use **`scripts/run-tests.sh`** (shared with Test Strategy).
