# Test Pattern Catalog

## Unit Test Patterns

### Simple Function Testing
- **Happy path**: valid input → expected output
- **Error path**: invalid input → expected error/exception
- **Boundary values**: min, max, zero, empty
- **Type variations**: different input types where applicable

### Stateful Object Testing
- **Initial state**: object created in expected initial state
- **State transitions**: each transition produces expected new state
- **Invalid transitions**: attempting illegal state changes
- **State recovery**: recovering from error states

### Async / Promise Testing
- **Success resolution**: promise resolves with expected value
- **Error rejection**: promise rejects with expected error
- **Timeout handling**: long-running operations timeout correctly
- **Concurrent operations**: multiple async operations in parallel
- **Cancellation**: aborted operations clean up correctly

## Integration Test Patterns

### API Testing
- **Request validation**: valid/invalid request formats
- **Response structure**: expected response schema
- **Error responses**: various error status codes (400/401/403/404/409/500/503)
- **Authentication**: auth required, auth missing, invalid auth, expired token
- **Rate limiting**: throttling behavior
- **Idempotency**: retried requests produce same result

### Database Testing
- **CRUD operations**: create, read, update, delete
- **Transaction handling**: commit, rollback, isolation levels
- **Constraint validation**: unique, foreign key, check constraints
- **Migration testing**: schema changes preserve existing data
- **Concurrent writes**: handling simultaneous modifications

### Service Integration
- **External service success**: normal operation
- **External service failure**: timeout, error, unavailable
- **Retry behavior**: transient failure recovery
- **Circuit breaker**: service degradation patterns
- **Contract testing**: provider/consumer API contracts

## Property Test Patterns

### Mathematical Properties
- **Roundtrip**: `f(f_inv(x)) == x`
- **Commutativity**: `f(a, b) == f(b, a)`
- **Associativity**: `f(a, f(b, c)) == f(f(a, b), c)`
- **Identity**: `f(x, identity) == x`
- **Distributivity**: `f(a, g(b, c)) == g(f(a, b), f(a, c))`

### Structural Properties
- **Idempotency**: `f(f(x)) == f(x)`
- **Monotonicity**: `a <= b → f(a) <= f(b)`
- **Invariants**: some property holds for all inputs
- **Consistency**: same input always produces same output

## E2E Test Patterns

### User Flow Testing
- **Critical path**: most important user journey
- **Error recovery**: user recovers from errors
- **State persistence**: state survives page navigation
- **Cross-browser**: works across browsers/devices

### Performance Testing
- **Load testing**: system handles expected load
- **Stress testing**: degrades gracefully under excess load
- **Latency testing**: response times within bounds
- **Resource usage**: memory/CPU within limits

## AAA Pattern (Arrange-Act-Assert)
Every test should follow:
1. **Arrange**: set up inputs and preconditions
2. **Act**: execute the behavior under test
3. **Assert**: verify the outcome
- Each test verifies ONE behavior
- Test name describes the behavior: `should_<result>_when_<condition>`
