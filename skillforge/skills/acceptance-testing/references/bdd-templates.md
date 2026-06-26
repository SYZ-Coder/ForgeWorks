# BDD Templates & Example Mapping

## BDD Framework Cheatsheet (by language)

| Language | Framework | Feature file | Location |
|----------|-----------|---------------|----------|
| JavaScript/TS | Cucumber.js | `.feature` | `features/` |
| Python | Behave / pytest-bdd | `.feature` | `features/` |
| Java/Kotlin | Cucumber-JVM | `.feature` | `src/test/resources/features/` |
| Ruby | Cucumber | `.feature` | `features/` |
| .NET | SpecFlow | `.feature` | `Features/` |

## Feature File Anatomy

```gherkin
@billing @critical    # tags for filtering
Feature: <business capability>
  <user story: As a... I want... So that...>

  Background:            # shared Given for all scenarios
    Given a logged-in customer

  @happy-path
  Scenario: <one specific behavior>
    Given <precondition>
    When <action>
    Then <observable outcome>
    And <additional outcome>

  @error-path
  Scenario Outline: <parameterized scenario>
    Given an order with total "<amount>"
    When the customer pays "<paid>"
    Then the payment is <status>
    Examples:
      | amount | paid | status   |
      | 100.00 | 100.00 | success |
      | 100.00 | 50.00  | failed  |
      | 0.00   | 0.00   | invalid |
```

## Example Mapping (before writing Gherkin)

A lightweight technique to discover acceptance criteria with stakeholders:
- **Story** (one card): the user story
- **Rules** (cards): acceptance criteria / business rules
- **Examples** (cards): concrete examples illustrating rules
- **Questions** (cards): unknowns to resolve

```
Story: Customer can refund an order
├── Rules:
│   - Full refund within 30 days
│   - Partial refund allowed
│   - Refund rejected after 30 days
├── Examples:
│   - 20 days ago, full pay → full refund
│   - 45 days ago → rejected
│   - 3 items, refund 1 → partial refund
└── Questions:
    - What about partially paid orders?
    - Currency conversion at refund time?
```

## Good vs Bad Acceptance Criteria

### Bad (implementation-coupled, vague)
```
❌ Test the refund function
❌ Verify it works correctly
❌ Check the API returns 200
❌ The orderStatus field is updated
```

### Good (behavior-focused, testable)
```
✅ Customer receives full refund within 30 days of order
✅ Refund after 30 days is rejected with clear error message
✅ Customer receives email confirmation after refund
✅ Partially refunded items are marked, others stay delivered
```

## Step Definition (glue code) example

```python
# behave Python example
@given('an order was placed {days:d} days ago')
def step_order_placed(context, days):
    context.order = create_order(days_ago=days)

@when('the customer requests a full refund')
def step_request_refund(context):
    context.response = context.order.request_refund(full=True)

@then('the order status becomes "{status}"')
def step_check_status(context, status):
    assert context.order.status == status
```

## Mapping Business Flows to Acceptance Tests

For each end-to-end business process:
1. List the steps (Order → Pay → Ship → Refund)
2. For each step, define acceptance criteria
3. Add cross-step criteria (consistency, timing, rollback)
4. Cover reversal paths (refund after ship, cancel after pay)
5. Cover concurrent paths (two refunds same order, cancel during ship)

## Checklist Before Calling Acceptance Complete
- [ ] Every requirement/user story has acceptance test(s)
- [ ] Tests use business language (Given/When/Then)
- [ ] Happy path + error path + boundary covered
- [ ] Concrete examples (not "works")
- [ ] Business stakeholder reviewed (not just developer guesses)
