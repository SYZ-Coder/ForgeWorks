---
name: Postmortem & Tech Debt
description: This skill should be used when the user asks to "write a postmortem", "incident retrospective", "what went wrong", "root cause of incident", "5 whys", "lessons learned", "track tech debt", "log technical debt", "prioritize tech debt", "code smell inventory", "should we refactor this", "when do we pay down debt", or mentions incident analysis, blameless postmortem, tech debt registry, or knowledge sinking after a bug/incident.
version: 0.1.0
---

# Postmortem & Tech Debt Skill

Sink knowledge after the fact: (A) **blameless postmortems** after incidents/regressions so the same failure never repeats, and (B) a **tech debt registry** so debt is tracked, prioritized, and paid down deliberately instead of accruing silently. The closing loop of the SDLC — without it, bugs get fixed but lessons are lost.

> Uses Bug Hunting's root-cause methodology (what invariant broke?) and Change Impact Analysis (what was the blast radius) as inputs.

## Core Principle: Learn Systemically, Track Debt Deliberately

A bug fixed without a postmortem recurs. Debt accrued without a registry compounds until it blocks velocity. So: every significant incident gets a blameless retrospective, and every piece of debt gets a tracked entry with a repayment plan. **Blameless** means fix the system, not the person.

## Part A: Blameless Postmortem

### When to write one
- Production incident or rollback
- A bug that reached users (not caught pre-release)
- A regression that slipped past Regression Acceptance
- A "near miss" with real blast radius (caught by luck)

### Methodology
1. **Timeline** — factual, time-stamped sequence (detection → triage → mitigation → resolution). No interpretation yet.
2. **Impact** — user/business blast radius (who affected, how long, what data)
3. **Root cause** (5 Whys) — ask "why" until you hit a systemic cause, not a person
   - ❌ "dev made a typo" → ✅ "no type-check caught it / no test covered that path"
4. **Contributing factors** — what stacked up to allow it (missing test? monitoring gap? rushed review?)
5. **What went well** — detection fast? rollback worked? (reinforce what to keep)
6. **Action items** — specific, owned, dated, prevent recurrence
   - Each item: owner, due date, and which skill/stage would have caught it (feeds back into the SDLC)
7. **Lessons** — the one-sentence takeaways

### Blameless rules
- Describe **what** happened and **why** the system allowed it — never **who** did it
- "Human error" is never a root cause; it's a symptom of a system that let a human fail
- The test of a good action item: it changes the **system**, not the person

### Feedback into the SDLC
Each action item maps to a skill stage that should have caught it:
- "no test for this path" → Test Strategy / Implementation Guide
- "regression slipped" → Regression Acceptance / Change Impact
- "deployed without rollback" → Release Ops
- "design allowed the race" → Design & API Design
This closes the loop — postmortem findings strengthen the skills.

## Part B: Tech Debt Registry

### What counts as debt
- Code smells, duplication, overly complex modules
- Missing tests / low coverage in critical paths
- Workarounds / `TODO`/`FIXME`/`HACK` left in code
- Outdated dependencies / deprecated APIs
- Missing documentation / stale docs
- Architectural drift from intended design

### Entry format (per debt item)
- **ID** — unique handle
- **Location** — `file:line` or module
- **Type** — code / test / design / docs / dependency / architecture
- **Severity** — Blocks-velocity / Risky / Cosmetic
- **Interest** — what gets worse if unpaid (the cost of NOT fixing)
- **Principal** — effort to fix
- **Trigger to pay** — when does this become urgent? (touches this code? pre-release? scale threshold?)
- **Status** — open / planned / paid

### Prioritization (when to pay debt)
Pay debt when:
- You're already touching that code (lowest marginal cost)
- It's blocking a feature (high interest)
- It's in a critical path with rising risk (pre-release, scale growth)
Don't pay debt when:
- Cosmetic and untouched (low interest, low traffic)
- Rewriting would risk more than it solves (pay interest, document it)

### Anti-pattern
- ❌ "Refactor everything" sprints — debt isn't paid in bulk, it's paid opportunistically
- ❌ Tracking debt without severity → everything feels equally important → nothing gets paid
- ❌ Silent debt accrual (workarounds with no tracked entry) → compounds invisibly

## Output Format
```
## Postmortem: <incident>
### Timeline: [time-stamped sequence]
### Impact: [blast radius]
### Root Cause (5 Whys): [systemic cause]
### Contributing Factors: [list]
### What Went Well: [list]
### Action Items: [owned, dated, maps-to-skill-stage]
### Lessons: [one-liners]

## Tech Debt Entry: <id>
### Location / Type / Severity / Interest / Principal / Trigger / Status
```

## Resources

For postmortem templates, 5-Whys walkthrough, debt registry schema, and prioritization rubrics, consult **`references/postmortem-templates.md`**.
For scanning codebase for debt markers (TODO/FIXME/HACK/XXX), use **`scripts/scan-tech-debt.sh`**.
