# Implementation Patterns

Deep reference for the Implementation Guide skill: TDD by code-type, conventional commits, test design patterns, self-check checklists.

## 1. TDD by Code Type

The red-green-refactor loop adapts to what you're testing:

### Pure logic (functions, calculators, parsers)
- Easiest to TDD — no side effects
- Test many cases per cycle: happy, boundary, error
- Property tests fit well (invariants over generated inputs)

### Stateful (services with internal state, state machines)
- Test state transitions explicitly: `before-state → action → after-state`
- One test per transition; cover illegal transitions (should reject)
- Reset state between tests — no shared state

### Async / concurrent
- Test observable outcomes, not timing
- Use deterministic concurrency primitives (latches, channels) — never `sleep` in tests
- Test race scenarios with controlled scheduling where possible

### IO-bound (DB, network, files)
- Test against the contract (interface), use fakes/stubs for the dependency
- Keep a few integration tests against the real thing (see Integration Testing skill)
- Don't unit-test the framework — test your logic around it

### API endpoints
- Test the **contract** (request → response/status/error), not the controller internals
- One test per acceptance criterion + one per error case in the error catalog
- Test that invalid input is rejected with the right error code

## 2. Conventional Commits

Format: `type(scope): subject`

| Type | When |
|------|------|
| `feat` | new feature (user-facing capability) |
| `fix` | bug fix (user-facing) |
| `refactor` | internal change, no behavior change |
| `test` | adding/fixing tests only |
| `docs` | documentation only |
| `chore` | build, deps, config, tooling |
| `perf` | performance improvement |
| `build` | build system / dependencies |

Rules:
- Subject in imperative mood ("add refund logic" not "added")
- Subject ≤ 72 chars
- Body explains **why**, not what (the diff shows what)
- Breaking change: `feat!:` or footer `BREAKING CHANGE: <desc>`
- One logical change per commit — if "and also", split it

## 3. Test Design Patterns

### Arrange-Act-Assert (AAA)
```
// Arrange — set up the scenario
// Act — the one thing under test
// Assert — the expected outcome
```
One Act per test. Multiple asserts OK if they verify the same behavior.

### Test naming
- Describe behavior, not implementation: `refund_within_30_days_returns_full_amount`
- Not: `test_refund_1` or `test_method`

### One concept per test
- A failing test should point to exactly one broken behavior
- If one test covers 5 things, a failure doesn't tell you which

### Don't test the framework
- Test YOUR logic, not that the language/framework works
- Mock boundaries, not internals

### Test data
- Realistic, minimal, meaningful (`order_20_days_old` not `order1`)
- Builders/factories for complex objects — don't repeat 50-line setup

## 4. Anti-Patterns (reject these)

- **Test-after**: writing tests after implementation → tests encode what was built, not what's needed
- **Implementation-coupled tests**: asserting on private methods / internal call counts → brittle
- **Giant tests**: one test covering 10 behaviors → failure is uninformative
- **Conditional test logic**: `if`/`try` in tests → hides failures
- **Sleep-based timing**: `sleep(100)` → flaky, slow
- **Shared mutable state across tests**: order-dependent, flaky

## 5. Pre-Review Self-Check Checklist

Before requesting review:
- [ ] Every acceptance criterion has ≥1 passing test
- [ ] Every error case in the error catalog has a test
- [ ] Tests follow AAA, one concept each
- [ ] No `TODO`/`FIXME` without a tracked follow-up
- [ ] No commented-out code
- [ ] No debug `print`/`console.log` left
- [ ] Lint passes (`eslint`, `flake8`, `golangci-lint`, etc.)
- [ ] Type-check passes (`tsc`, `mypy`, etc.)
- [ ] Contract implemented exactly (no extra/missing fields)
- [ ] Conventional commit messages
- [ ] Change Impact must-run test set all green
- [ ] No unrelated changes in the branch

## 6. Refactor-Only Loop

When the task is pure refactoring (no behavior change):
1. Ensure existing tests cover current behavior (if not, add characterization tests first)
2. Refactor in small steps, **tests stay green at every step**
3. Commit at each stable green point
4. If a test breaks during refactor → you changed behavior, decide: was the test right? is the refactor wrong?

## 7. When to Stop Implementing (YAGNI)

- Implement the acceptance criteria. Nothing more.
- "This might be useful later" → no. Add it when there's a requirement.
- If you find a genuinely needed extra capability → it's a new story, route it through Requirement Analysis
