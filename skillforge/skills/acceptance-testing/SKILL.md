---
name: Acceptance Testing
description: This skill should be used when the user asks to "write acceptance tests", "verify business requirements", "acceptance criteria", "BDD", "Gherkin", "user story testing", "functional testing", "does this meet requirements", or needs to validate software against business needs, product requirements, or user stories.
version: 0.1.0
---

# Acceptance Testing Skill

Validate software against business requirements. Distinct from technical tests (unit/integration), acceptance tests verify the software does what the **business actually needs**.

## Core Principle: Business-Driven

Acceptance tests are defined by **business behavior**, not implementation. They:
- Are written in business language (not code jargon)
- Map directly to user stories / requirements
- Answer: "Does this do what the customer needs?"
- Serve as living specification (if the test passes, the requirement is met)

## Methodology

### Step 1: Extract Acceptance Criteria
From each requirement / user story, derive acceptance criteria:
- **Given** some precondition
- **When** an action happens
- **Then** this outcome should occur

Each criterion = one acceptance test.

### Step 2: Define User Stories
```
As a <role>
I want <capability>
So that <business value>
```
- One story may have multiple acceptance criteria
- Each story maps to a set of acceptance tests

### Step 3: Choose Format
- **BDD (Behavior-Driven Development)**: Given/When/Then in natural language (Cucumber, Behave, SpecFlow)
- **Specification by Example**: concrete examples as the spec
- **Checklist**: simpler acceptance criteria as a checklist
- **Example Mapping**: examples + questions + rules per story

### Step 4: Map Business Flows
Identify end-to-end business processes (not single functions):
- Order → Pay → Ship → Refund
- Register → Verify email → Login → Onboard
- Cart → Checkout → Payment → Confirmation

## BDD / Gherkin Pattern

```gherkin
Feature: Payment Refund
  As a customer
  I want to refund an order
  So that I get my money back when unsatisfied

  Scenario: Full refund within 30 days
    Given an order was placed 20 days ago
    And the order was fully paid
    When the customer requests a full refund
    Then the refund amount equals the order total
    And the order status becomes "refunded"
    And the customer receives a confirmation email

  Scenario: Partial refund
    Given an order has 3 items
    When the customer refunds 1 item
    Then only that item's amount is refunded
    And the other items remain "delivered"

  Scenario: Refund after 30 days rejected
    Given an order was placed 45 days ago
    When the customer requests a refund
    Then the request is rejected
    And an error "refund period expired" is shown
```

## Common Pitfalls
- ❌ Testing implementation not behavior ("verify function returns true" vs "customer can log in")
- ❌ Acceptance criteria too vague ("works correctly") → make them concrete & testable
- ❌ Coupling tests to UI → brittle, breaks on redesign
- ❌ No business input → developers guess what customer needs

## Test Data Considerations
- Use realistic business data (realistic names, amounts, edge amounts like $0.01)
- Anonymize PII (use fake names/emails)
- Cover boundary business cases (minimum order, maximum cart, currency edge)

## Resources

For full BDD framework guides and example-mapping templates, consult **`references/bdd-templates.md`**.

## Output Guidelines
- Map each test to a business requirement / user story
- Use Given/When/Then in business language
- Cover happy path + business-relevant error paths
- Make criteria concrete and testable (no "works correctly")
