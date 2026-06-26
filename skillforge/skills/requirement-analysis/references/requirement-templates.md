# Requirement Analysis Templates

Deep reference for the Requirement Analysis skill: INVEST detail, ambiguity question bank, DoD templates, example-mapping.

## 1. INVEST Detail

| Letter | Meaning | Smell when violated |
|--------|---------|---------------------|
| I | Independent — can be built in any order | story depends on another unfinished story |
| N | Negotiable — details can be discussed | locked to one implementation |
| V | Valuable — delivers business value | "refactor X" with no user-facing outcome |
| E | Estimable — can be sized | too vague to estimate |
| S | Small — fits in one iteration | epic-sized, needs splitting |
| T | Testable — clear pass/fail | "works correctly", "fast" with no number |

## 2. Ambiguity Question Bank

Force these questions on every requirement; if the requirement doesn't answer them, it's a clarification:

### Input
- What's the expected shape/format of input?
- What if input is empty / null / missing fields?
- What's the max size? Unicode / special chars?
- Who can provide this input (authz)?

### Behavior
- What happens on failure / partial failure?
- Is the operation idempotent? What if called twice?
- What ordering guarantees (if any)?
- What are the valid state transitions?

### External
- What if the dependency is down / slow / returns unexpected?
- What's the timeout / retry policy?
- Are we assuming an external service never returns null?

### Non-functional
- Expected throughput / latency target (with a number)?
- Availability / durability requirement?
- Data retention / privacy (PII) requirements?
- Concurrency: how many simultaneous actors?

### Scope
- What is explicitly NOT in scope?
- Backward compatibility: does this break existing consumers?
- Rollback: what if we need to undo after release?

## 3. Acceptance Criteria Patterns

### Concrete-over-vague
- ❌ "the refund works correctly"
- ✅ "Given an order paid $100 20 days ago, When the customer requests a full refund, Then $100 is refunded and order status becomes 'refunded'"

### Cover failure paths, not just happy
- success + business-relevant failures (expired, insufficient, unauthorized, concurrent)

### Example Mapping (per story)
- **Rule**: a business rule the story enforces
- **Example**: concrete instance of the rule
- **Question**: an unknown that needs stakeholder input
- 1 story → several rules → each rule → several examples

## 4. Definition of Done (DoD) Template

Base DoD (adapt per project):
- [ ] All acceptance criteria pass
- [ ] Unit tests written and passing (coverage target met)
- [ ] Edge cases identified and tested
- [ ] No open clarification questions
- [ ] Integration points verified
- [ ] Security review done for input-touching code
- [ ] Documentation updated (API doc, changelog if user-facing)
- [ ] Migration / rollback plan documented (if data change)
- [ ] Code reviewed, no Critical findings
- [ ] Monitored: alerts/metrics added if production-impacting

## 5. Impact Scope Worksheet

For each requirement, list:
- **Directly touched modules**: code that will change
- **Read dependencies**: what the changed code reads from
- **Write dependencies**: what the changed code writes to
- **Downstream consumers**: services/jobs that depend on changed outputs
- **Data shape changes**: schema/migration needed? backward compatible?
- **Config changes**: feature flags, env vars, thresholds
- **Test impact**: which existing tests may need updating

This worksheet is the input to the Change Impact Analysis skill.
