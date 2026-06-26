---
name: Design & API Design
description: This skill should be used when the user asks to "design the solution", "API design", "interface design", "data model", "technical approach", "design review", "architecture decision", "ADR", "contract-first design", "OpenAPI", "schema design", "review this design", or mentions solution design, API contract definition, or technical trade-off evaluation before implementation.
version: 0.1.0
---

# Design & API Design Skill

Design the solution **before** code: contract-first API design, data model, and a recorded architecture decision (ADR). Goal: decide the "how" once, review it adversarially, and avoid rewriting during implementation. Sits between Requirement Analysis (the "what") and Implementation (the "build").

## Core Principle: Contract-First, Decision-Recorded

The most expensive design mistakes are the unexamined ones. So: define the **interface contract first** (consumers can build against it immediately), write down **why** each decision was made (ADR), and **review the design adversarially** before a line of code exists.

## Methodology

### Step 1: Restate the Problem (from Requirement Analysis)
- Carry forward the acceptance criteria and impact scope from Requirement Analysis
- Confirm: this design must satisfy these criteria and stay within this scope

### Step 2: Contract-First API Design
Define the interface before implementation:
- **Endpoints / operations**: name, method, path, purpose
- **Request schema**: fields, types, required/optional, constraints, examples
- **Response schema**: success + error shapes, status codes
- **Errors**: explicit error catalog (code, message, when)
- **Idempotency**: is the operation idempotent? how are retries handled?
- **Pagination / filtering / sorting**: if list operations exist
- **Versioning**: how will breaking changes be versioned?
- Emit as OpenAPI/JSON Schema so it's machine-checkable and consumers can mock against it

### Step 3: Data Model Design
- Entities, relationships, cardinality
- Primary/foreign keys, indexes (query-driven indexing)
- Constraints and invariants (uniqueness, not-null, referential integrity)
- Migrations: is the change backward-compatible? can it be rolled back?
- Data lifecycle: retention, archival, PII handling

### Step 4: Architecture Decision Record (ADR)
For each non-trivial decision, record:
- **Context**: what's the problem and constraints?
- **Options considered**: 2+ alternatives with trade-offs
- **Decision**: which option, and why
- **Consequences**: what this enables and what it costs
- Lightweight ADRs beat unwritten decisions — they prevent "why did we do this?" later

### Step 5: Adversarial Design Review
Reuse Code Review Checklist's verification patterns on the **design** (not code):
- **Correctness lens**: can the design satisfy every acceptance criterion?
- **Failure lens**: what happens when each dependency fails? partial failure?
- **Scale lens**: does it hold at 10× / 100× current load?
- **Change lens**: how hard to evolve without breaking consumers?
- **Security lens**: where does untrusted data enter? authz boundaries?
- Kill the design (iterate) if it can't satisfy a criterion — cheaper now than after build

## Design Smells (reject the design if present)
- ❌ No error contract defined (errors are where integrations break)
- ❌ Breaking change with no migration path
- ❌ Tight coupling: one change forces changes in unrelated consumers
- ❌ Hidden state / side effects not declared in the contract
- ❌ Premature optimization without a measured need
- ❌ No ADR for a decision that has real alternatives

## Output Format
```
## Design & API Design
### Problem: [restated from Requirement Analysis]
### API Contract: [endpoints + schemas + error catalog + idempotency + versioning]
### Data Model: [entities, indexes, constraints, migration plan]
### ADRs: [list of decisions with rationale]
### Adversarial Review: [N lenses checked, M risks]
### Gate: [DESIGN APPROVED | REJECTED — reasons]
```

## Gate
Proceed to Implementation **only when**: contract satisfies all acceptance criteria, error catalog complete, migration/rollback path defined, adversarial review passed. A rejected design loops back to Step 2.

## Notes
- This skill defines contracts — implementation specifics belong in the Implementation Guide skill
- For breaking changes, the migration plan is mandatory, not optional
- The API contract doubles as the seed for Integration Testing's consumer-driven contracts

## Resources

For API design checklists, error-catalog templates, ADR format, and schema-design anti-patterns, consult **`references/design-checklist.md`**.
For automated contract linting (find undocumented endpoints, missing error schemas, non-versioned breaking changes), use **`scripts/scan-api-contract.sh`**.
