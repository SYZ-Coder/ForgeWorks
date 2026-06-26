# Coverage Improvement Strategies

## Strategy 1: Gap-Fill Approach
- Run coverage report to identify uncovered lines/branches
- For each gap, write a specific test targeting that code path
- Re-run coverage to verify improvement
- Repeat until coverage target met
- **Best for**: projects with existing tests but low coverage

## Strategy 2: Priority-Driven Approach
- Start with P0 functions (critical paths)
- Ensure 100% P0 coverage before moving to P1
- Target: P1 ≥80%, P2 ≥60%, P3 ≥40%
- **Best for**: new projects or modules with no existing tests

## Strategy 3: Error-Path-First Approach
- First cover all error handling and exception paths
- Then cover main success paths
- Finally cover edge cases and boundary conditions
- **Best for**: systems where failure handling is critical (payments, auth, data processing)

## Strategy 4: Dependency-Driven Approach
- Start from leaf nodes (functions with no dependencies)
- Move upward to functions calling leaf nodes
- Finally test integration points
- **Best for**: large codebases with complex dependency graphs

## Coverage Tools by Language

| Language | Coverage Tool | Command |
|----------|--------------|---------|
| JavaScript/TS | Jest | `jest --coverage` |
| JavaScript/TS | Istanbul/nyc | `nyc npm test` |
| Python | coverage.py | `python -m coverage run && python -m coverage report` |
| Python | pytest-cov | `pytest --cov` |
| Java | JaCoCo | `mvn test jacoco:report` |
| Go | go test | `go test -cover ./...` |
| Rust | tarpaulin | `cargo tarpaulin --out Stdout` |
| C/C++ | gcov | `gcov source.c` |

## Coverage Metrics Explained

- **Line coverage**: % of source code lines executed during tests
- **Branch coverage**: % of decision branches (if/else, switch) taken
- **Function coverage**: % of functions/methods called
- **Path coverage**: % of unique execution paths traversed (hard to achieve 100%)

## Setting Realistic Targets

- **80% line coverage**: good target for production code
- **70% branch coverage**: reasonable for decision points
- **100% P0 function coverage**: must-have for critical paths
- **Don't chase 100%**: last 10-20% costs exponentially more effort — diminishing returns
