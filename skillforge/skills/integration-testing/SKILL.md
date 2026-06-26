---
name: Integration Testing
description: This skill should be used when the user asks to "write integration tests", "test service interaction", "integration test", "contract testing", "mock strategy", "test environment", "testcontainers", "multi-service test", "API contract", or mentions testing between services, modules, databases, or external dependencies.
version: 0.1.0
---

# Integration Testing Skill

Integration testing methodology for multi-component interactions. Distinct from unit tests (which test isolated logic), integration tests verify components work together correctly.

## Core Distinction: Unit vs Integration vs E2E

| Level | Scope | Speed | What it verifies |
|-------|-------|-------|-----------------|
| **Unit** | single function/module | fast (ms) | isolated logic correctness |
| **Integration** | 2+ components together | medium (100ms-s) | component interaction, contracts |
| **E2E** | full user journey through system | slow (s-min) | business outcome |

## Methodology

### Step 1: Identify Integration Points
- Service-to-service calls (REST/gRPC/GraphQL)
- Database interactions (CRUD, transactions, migrations)
- Message queue producers/consumers
- External API dependencies
- Shared state (cache, filesystem)

### Step 2: Choose Test Boundary
- **Narrow integration**: one component + its direct deps (e.g., service + DB)
- **Broad integration**: multiple services together (e.g., order + payment + inventory)
- **Start narrow, broaden as confidence grows** — narrow tests are cheaper and faster

### Step 3: Dependency Strategy
Decide per dependency (see `references/dependency-strategies.md` for detail):
- **Real**: use real DB/queue when feasible (more realistic, catches integration bugs)
- **Mock**: stub external APIs you don't control (deterministic, fast)
- **Fake**: lightweight in-memory implementation (e.g., in-memory DB)
- **Record/Replay**: capture real responses, replay (VCR-style)

## Key Patterns

### Contract Testing (Consumer-Driven Contracts)
- **Producer** publishes its API contract (schema/OpenAPI)
- **Consumer** writes tests against the contract (Pact)
- Verify producer still satisfies consumer expectations
- Catches breaking changes before deploy

### Test Environment
- **Testcontainers**: spin up real DB/queue in Docker per test
- **docker-compose**: multi-service local environment
- **Database isolation**: transaction rollback / clean slate per test
- **Fixture management**: seed known data before, clean after

### Data Flow Verification
- Trace data across components (order created → payment processed → inventory updated)
- Verify consistency at each hop
- Check eventual consistency windows (async/event-driven)

## Common Pitfalls
- ❌ Over-mocking (mock everything → tests pass but production breaks)
- ❌ Shared state between tests (flaky, order-dependent)
- ❌ Real external calls without timeout/retry (slow, flaky)
- ❌ No cleanup → state pollution → flaky failures

## Resources

For detailed mock/fake/stub decision guide and examples, consult **`references/dependency-strategies.md`**.
For automated multi-service test setup, use **`scripts/setup-test-env.sh`**.

## Output Guidelines
- Specify test boundary (narrow vs broad) and what components are involved
- Recommend dependency strategy per component (real/mock/fake)
- Address environment setup, isolation, and cleanup
- Flag flakiness risks (timing, shared state, external calls)
