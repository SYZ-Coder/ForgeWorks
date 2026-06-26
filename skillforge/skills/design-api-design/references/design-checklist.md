# Design Checklist & Templates

Deep reference for the Design & API Design skill: API design rules, error catalog, ADR format, data model checklist, design anti-patterns.

## 1. API Design Rules

### Naming
- Consistent casing (camelCase JSON fields / snake_case per convention — pick one, stick everywhere)
- Plural for collections (`/orders`), singular for a single resource action
- Verbs in URLs only when not CRUD (`/orders/{id}/refund` action)
- Predictable: if you know one endpoint, you can guess related ones

### Request / Response
- Every mutating operation has a defined idempotency strategy
- Every list operation defines pagination, filtering, sorting
- Every response has a stable, versioned shape
- Don't leak internal IDs / structures that aren't part of the contract

### Status Codes (minimal sane set)
- 200 success, 201 created, 204 no content
- 400 bad request (validation), 401 unauthenticated, 403 unauthorized, 404 not found, 409 conflict, 422 unprocessable
- 429 rate limited, 5xx server errors
- Avoid using 200 for errors (REST-uniform clients break)

### Versioning
- Breaking changes (removed field, changed type, changed semantics) require a version bump
- Non-breaking (added optional field) does not
- Pick a versioning scheme (path `/v2`, header) and apply consistently

## 2. Error Catalog Template

```
| Code | HTTP | When | Message (user-safe) | Retryable |
|------|------|------|----------------------|-----------|
| ORDER_NOT_FOUND | 404 | order id doesn't exist | "Order not found" | No |
| REFUND_EXPIRED | 409 | refund window passed | "Refund period expired" | No |
| PAYMENT_FAILED | 422 | downstream payment declined | "Payment could not be processed" | Yes (backoff) |
```
Rules:
- Codes are stable, machine-readable identifiers (consumers branch on these, never on message text)
- Messages are user-safe (no stack traces, no internal paths)
- Retryable flag tells consumers whether to retry

## 3. ADR (Architecture Decision Record) Format

```
# ADR-NNN: <Title>
Date: <date>
Status: Proposed | Accepted | Superseded by ADR-MMM

## Context
<problem + constraints + forces>

## Options Considered
### Option A: <name>
- Pros:
- Cons:
### Option B: <name>
- Pros:
- Cons:

## Decision
<chosen option + why>

## Consequences
- Enables:
- Costs / trade-offs:
- Follow-ups:
```
Rules:
- Always consider ≥2 options (a decision with no alternative isn't a decision)
- "Superseded" links preserve history — never delete an ADR

## 4. Data Model Checklist

- [ ] Every entity has a defined primary key
- [ ] Foreign keys have indexes (query-driven indexing — index what you filter/sort by)
- [ ] Uniqueness constraints explicit
- [ ] NOT NULL where the invariant requires it
- [ ] Referential integrity enforced (or documented why not)
- [ ] Soft-delete strategy defined (if used) — and its query implications
- [ ] Timestamps (created/updated) where auditability matters
- [ ] PII columns marked (for encryption / retention / access control)
- [ ] Migration is reversible (down migration exists)
- [ ] Migration is deployable without downtime (expand-then-contract pattern)

### Expand-then-Contract (zero-downtime migration)
1. Deploy code that writes to BOTH old and new schema (expand)
2. Backfill / migrate existing data
3. Deploy code that reads from new schema
4. Remove old column (contract) — in a later release

## 5. Design Anti-Patterns

- **Leaky abstraction**: contract exposes internal data structures
- **Chatty API**: requires N round-trips for one logical operation
- **Stringly-typed**: enums as free-form strings instead of constrained codes
- **God endpoint**: one endpoint doing everything
- **Implicit ordering**: contract doesn't state ordering guarantees but consumers rely on them
- **Synchronous where async fits**: long operations blocking a request thread
- **No backpressure**: unbounded queues / unbounded retries

## 6. Adversarial Review Lenses (reuse from Code Review Checklist)

Apply each lens to the design:
- **Correctness**: every acceptance criterion has a design path that satisfies it?
- **Failure**: each dependency failing → defined behavior? partial failure?
- **Scale**: holds at 10×/100×? what's the bottleneck?
- **Change**: evolving without breaking consumers? versioning in place?
- **Security**: untrusted input boundaries marked? authz on every privileged path?
- **Observability**: can we tell what's happening in production? metrics/logs/traces?

A design failing any lens → iterate before implementation.
