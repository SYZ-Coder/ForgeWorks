---
name: Test Strategy
description: This skill should be used when the user asks to "write tests", "add test coverage", "how to test this", "generate unit tests", "test strategy", "coverage", "what tests should I write", or mentions testing methodology, test planning, TDD, or testing approach.
version: 0.1.0
---

# Test Strategy Skill

Design a testing approach before writing tests. Strategy ensures comprehensive coverage; writing tests without strategy leads to gaps.

## Methodology

### Step 1: Target Analysis
- Identify all public interfaces, functions, classes
- Classify by type: pure logic / stateful / async / IO-bound
- Map input/output domains for each function
- Identify dependencies and integration points

### Step 2: Category Selection (per target)
- **Unit tests**: pure logic, stateless functions, utility methods
- **Integration tests**: multi-component interactions, API calls, database
- **Property tests**: mathematical invariants, roundtrip properties
- **Edge case tests**: boundary values, empty inputs, extreme values
- **Error path tests**: exception handling, failure modes, recovery

### Step 3: Priority Assignment
- **P0**: critical paths (must never break, user-facing, data integrity)
- **P1**: common scenarios (normal usage flows, typical inputs)
- **P2**: edge cases (boundary values, unusual inputs, error conditions)
- **P3**: defensive tests (regression prevention, compatibility, performance)

### Step 4: Coverage Targets
- Line coverage: ≥80% for P0/P1, ≥60% for P2
- Branch coverage: ≥70% for decision points
- Path coverage: all critical execution paths covered
- **Don't chase 100%**: last 10-20% costs exponentially more effort

## Pattern Library & Coverage Tools

For full test pattern catalog (unit/integration/property/e2e, happy/error/boundary patterns), consult **`references/test-patterns.md`**.
For coverage improvement strategies and language-specific coverage tools, consult **`references/coverage-strategies.md`**.
For automated test execution and coverage analysis, use **`scripts/run-tests.sh`** and **`scripts/analyze-coverage.sh`**.

## Output Guidelines

- Always specify test file location and naming convention
- Include priority levels (P0-P3) for each suggested test
- Provide concrete test scenarios, not vague "test this"
- Reference explicit coverage targets
- Recommend a category per target before listing scenarios
