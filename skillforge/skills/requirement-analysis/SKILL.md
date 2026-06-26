---
name: Requirement Analysis
description: This skill should be used when the user asks to "analyze this requirement", "break down the requirement", "clarify requirements", "what does the customer actually need", "write user stories", "acceptance criteria upfront", "INVEST", "requirement decomposition", "scope a feature", "definition of done", or mentions requirements gathering, business analysis, requirement clarification, or feature scoping before development.
version: 0.1.0
---

# Requirement Analysis Skill

Analyze and decompose a requirement **before** any design or code. Goal: eliminate "built the wrong thing" by surfacing ambiguity, defining acceptance criteria upfront, and estimating impact scope. This is the front-end of the whole SDLC — its outputs feed directly into Acceptance Testing and Design.

## Core Principle: Clarify Before Build

The cost of a misunderstood requirement compounds: 1× to fix at requirement, 10× at design, 100× after release. So this skill's job is to **find everything ambiguous now** and convert it into concrete, testable acceptance criteria.

## Methodology

### Step 1: Restate the Requirement in Your Own Words
- Paraphrase the requirement back to confirm understanding
- Identify the **who** (role), **what** (capability), **why** (business value)
- If you can't restate it cleanly, the requirement is ambiguous — flag it

### Step 2: Decompose with INVEST
Split the requirement into stories that are:
- **I**ndependent, **N**egotiable, **V**aluable, **E**stimable, **S**mall, **T**estable
- A story failing INVEST is a smell — too big, too vague, or untestable
- Output: a story list, each with a one-line capability

### Step 3: Surface Ambiguity (Clarification Backlog)
Actively hunt for what's **not stated**:
- Edge cases the requirement is silent on (what if X fails? empty? concurrent?)
- Implicit assumptions (about input shape, ordering, external behavior)
- Out-of-scope boundaries (what explicitly is NOT being built?)
- Non-functional needs (performance, scale, availability, security)
- Each ambiguity → a **clarification question** for the stakeholder
- Default: **never guess on a requirement** — list it as a question

### Step 4: Acceptance Criteria Upfront (Given/When/Then)
Define acceptance **before** design, not after coding:
- Each story → 1+ acceptance criteria in Given/When/Then
- Cover happy path + business-relevant failure paths
- Each criterion must be **concrete and testable** (no "works correctly")
- These criteria are the **contract** handed to Acceptance Testing — they must map 1:1

### Step 5: Impact Scope Assessment
- What existing features/modules does this touch?
- Which dependencies are involved (services, data, config)?
- Who are the downstream consumers that may break?
- Output feeds the Change Impact Analysis skill

### Step 6: Definition of Done (DoD)
- Explicit checklist of what "done" means (not just "code written")
- Include: acceptance criteria met, tests pass, docs updated, no open clarifications

## Pitfalls
- ❌ Accepting vague requirements ("make it fast", "works correctly") — force concrete definitions
- ❌ Designing solutions here — this skill is about **what** and **why**, not **how** (that's Design)
- ❌ Skipping clarification — guessing silently creates the most expensive bugs
- ❌ Writing acceptance criteria after coding — they bias toward what was built, not what's needed

## Output Format
```
## Requirement Analysis
### Restatement: [one-paragraph understanding]
### Stories (INVEST-checked): [list]
### Clarification Backlog: [N open questions for stakeholder]
### Acceptance Criteria (Given/When/Then): [per story]
### Impact Scope: [touched modules, deps, downstream consumers]
### Definition of Done: [checklist]
### Gate: [READY FOR DESIGN | BLOCKED — open clarifications]
```

## Gate
Proceed to Design **only when**: all critical clarifications resolved, acceptance criteria written, DoD defined. Unresolved clarifications block downstream work.

## Resources

For INVEST walkthrough, ambiguity-hunting question banks, and DoD templates, consult **`references/requirement-templates.md`**.
For automated extraction of acceptance-criteria-shaped sentences from requirement text, use **`scripts/extract-acceptance-criteria.sh`**.
