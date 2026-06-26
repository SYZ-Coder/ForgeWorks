# Postmortem & Tech Debt Templates

Deep reference for the Postmortem & Tech Debt skill: postmortem template, 5-Whys, blameless rules, debt registry schema, prioritization rubric, debt-payment triggers.

## 1. Postmortem Template (fill-in)

```markdown
# Postmortem: <short title>
Date: <date>
Severity: <SEV1/SEV2/SEV3>
Status: <investigating | resolved | action-items-open>

## Summary
<one-paragraph: what happened, impact, duration>

## Timeline (UTC)
- T0 — detection (how: alert? user report?)
- T+? — triage
- T+? — mitigation (rollback? fix-forward? flag off?)
- T+? — resolution
- T+? — post-deploy verified healthy

## Impact
- Users affected: <count/segment>
- Duration: <minutes>
- Data: <any loss/corruption?>
- Business: <revenue/SLA impact>

## Root Cause (5 Whys)
1. Why did <symptom> happen? → <answer>
2. Why <answer>? → <answer>
3. Why <answer>? → <answer>
4. Why <answer>? → <answer>
5. Why <answer>? → <SYSTEMIC root cause>
Root cause: <the system-level cause>

## Contributing Factors
- <e.g., no test covered this path>
- <e.g., monitoring didn't alert on this signal>
- <e.g., review rushed>

## What Went Well
- <e.g., detection within 2 min>
- <e.g., rollback executed in 3 min>

## Action Items
- [ ] <action> — owner: X — due: Y — would-have-been-caught-by: <skill/stage>
- [ ] <action> — owner: X — due: Y — would-have-been-caught-by: <skill/stage>

## Lessons
- <one-liner takeaway 1>
- <one-liner takeaway 2>
```

## 2. 5-Whys Walkthrough

The goal: reach a **systemic** cause, not a person.

Bad chain (stops at a person):
```
Why did prod break? → dev deployed bad code.
→ WRONG: action = "dev should be more careful" (blames person, system unchanged)
```

Good chain (reaches system):
```
Why did prod break? → bad code reached prod
Why did bad code reach prod? → no test caught it
Why no test? → that path had no coverage
Why no coverage? → Regression Acceptance must-run set didn't include it
Why not? → Change Impact Analysis missed this caller
→ ROOT CAUSE: impact tracing doesn't reach transitive callers
→ action: enhance trace-impact.sh to do a second pass on callers (owner, due)
```

Test: does the action change the **system**? If yes, good. If it changes a **person**, keep asking why.

## 3. Blameless Rules (quick reference)

- Describe what & why the system allowed it — never who
- "Human error" is a symptom, not a cause
- Assume everyone acted reasonably given the info they had
- The action items must change the system (tests, monitors, gates, design)
- Reward detection/mitigation — don't punish honest mistakes

## 4. Tech Debt Registry Schema

```
| ID | Location | Type | Severity | Interest (cost if unpaid) | Principal (effort) | Trigger-to-pay | Status |
|----|----------|------|---------|--------------------------|--------------------|----------------|--------|
| TD-001 | payment/refund.go:120 | code | Risky | race on concurrent refunds | 2d | touching payment code | open |
| TD-002 | auth/* | test | Blocks-velocity | no coverage, breaks often | 3d | pre-release | planned |
| TD-003 | utils/format.go | docs | Cosmetic | none urgent | 0.5d | when touching | open |
| TD-004 | dep: old-oauth-lib | dependency | Risky | CVE risk, deprecated API | 1d | quarterly audit | open |
```

## 5. Severity Definitions

| Severity | Definition | Pay when |
|----------|------------|----------|
| Blocks-velocity | slows every change in the area | soon — high interest |
| Risky | latent risk (security/perf/correctness) | before next release in that area |
| Cosmetic | readability/maintainability, low risk | opportunistically when touching |

## 6. Prioritization Rubric (debt score)

Score = Interest × TouchProximity × Criticality:

| Factor | Low (1) | Med (2) | High (3) |
|--------|---------|---------|----------|
| Interest (cost if unpaid) | cosmetic | slows dev | breaks/risks prod |
| Touch proximity | untouched, low traffic | occasionally touched | being touched now |
| Criticality (path) | admin/internal | common path | crown-jewel (payment/auth) |

- Score ≥ 7 → pay now (high interest + being touched + critical)
- 4-6 → plan into next iteration touching that area
- ≤ 3 → log, pay opportunistically

## 7. Debt-Payment Anti-Patterns

- ❌ Bulk "refactor sprints" — pay opportunistically when touching, not in isolation
- ❌ Severityless registry — everything feels equal → nothing paid
- ❌ Silent workarounds (no `TODO`/no registry entry) — invisible debt
- ❌ Paying principal > interest (rewriting risks more than it solves) — pay interest, document
- ❌ Paying debt without a regression test — the refactor can reintroduce the bug

## 8. Feeding Back Into the SDLC

Every debt item and every postmortem action item should map to a skill/stage:
- Debt of type `test` → Test Strategy / Implementation Guide
- Debt of type `design` → Design & API Design
- Action "monitoring missed it" → Release Ops (golden signals)
- Action "regression slipped" → Change Impact Analysis / Regression Acceptance

This makes the registry a **backlog of skill improvements**, closing the loop from "incident" back to "stronger skills."
