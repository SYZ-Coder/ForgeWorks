# Dependency Strategies for Integration Tests

Decide per dependency: real / mock / fake / record-replay. The default reflex "mock everything" is the #1 cause of integration tests that pass but let production break.

## Decision Guide

| Dependency Type | Recommended Strategy | Why |
|----------------|---------------------|-----|
| **Database you own** | Real (testcontainers) | Catches schema/transaction bugs mocks miss |
| **Internal service you own** | Real or Contract test | Verify actual interaction |
| **External API (3rd party)** | Mock / Record-Replay | You don't control it; needs determinism |
| **Message queue** | Real (testcontainers) or embedded | Tests producer/consumer wiring |
| **File system** | Temp dir / Fake FS | Deterministic, isolated |
| **Time/clock** | Inject (mock clock) | Deterministic time-dependent tests |
| **Random** | Inject seed | Reproducible failures |

## When to Mock vs Use Real

### Use REAL when
- Testing your own component's integration with its storage (DB/queue/cache)
- The integration logic itself is what you're testing
- Mocking would hide the bug class you're testing for
- Fast enough (testcontainers start in ~1s)

### Use MOCK when
- External dependency you don't control (3rd party API)
- Dependency is slow/flaky/unavailable
- You need to simulate error conditions (timeout, 500, malformed response)
- Testing your component's error handling of the dependency

### Use FAKE when
- A real implementation is too heavy but you need realistic behavior
- In-memory DB (sqlite/sqlite-in-memory) instead of full Postgres
- Fake SMTP/HTTP server for integration tests
- Fakes must be maintained to match real behavior — don't let them drift

## Contract Testing Detail (Pact-style)

**Problem**: service A calls service B. A's tests mock B; B's tests don't know about A. B changes its API → B's tests pass → A breaks in production.

**Solution** (Consumer-Driven Contract):
1. **Consumer (A)** writes tests that record what it expects from B → produces a "contract" (JSON of expected requests/responses)
2. **Provider (B)** runs a verification: replay the contract against itself
3. If B's response doesn't match the contract → B's CI fails BEFORE deploy

```
A's tests → generate contract.json → shared (e.g., Pact Broker)
                                      ↓
B's CI: verify contract.json against B → fail if B drifted
```

## Mock Patterns (when mocking is right)

- **Stub**: return canned response (`getUser returns {id:1}`)
- **Spy**: record calls made to dependency (`assert sendEmail called with x`)
- **Fake**: simplified working implementation (in-memory store)
- **Mock server**: real HTTP server returning scripted responses (WireMock, nock)

## Test Data Management

- **Fixtures**: known seed data (JSON/YAML), loaded before test
- **Factories**: programmatic data builders (Factory Boy, etc.) for varied data
- **Transaction rollback**: wrap each test in a transaction, roll back after (fast, isolated)
- **Truncate between suites**: for tests that can't use rollback
- **NEVER** share mutable state across tests → flaky, order-dependent

## Flakiness Prevention
- Set explicit timeouts (don't wait forever for external calls)
- Poll for async results instead of fixed sleeps (`waitUntil` not `sleep(5)`)
- Retry transient failures in test infra (not in production code)
- Isolate: each test cleans up after itself
- Randomize test order in CI to catch order dependencies
