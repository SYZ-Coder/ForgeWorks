# SDLC Orchestration Flow

Deep reference for the SDLC Orchestrator skill: stage handoff contracts, skip/N/A rules, context carry-forward, and when to use the orchestrator vs a single skill.

## 1. Stage Handoff Contracts (what each stage passes to the next)

| From → To | Handoff artifact |
|-----------|-------------------|
| Requirement → Design | acceptance criteria (Given/When/Then) + impact scope |
| Design → Implementation | API contract + data model + ADRs + error catalog |
| Implementation → Pre-Merge | code + tests + self-check report |
| Pre-Merge → Test Pipeline | review findings (coverage gaps to address) |
| Test Pipeline → Regression | acceptance scenarios + coverage + edge gaps |
| (all) → Regression | change diff + Change Impact must-run set |
| Regression → Release Ops | regression verdict + smoke set + impact risk score |
| Release Ops → (done) | release outcome + changelog |

Each artifact must be concrete; a vague handoff ("code is done") is not a valid gate pass.

## 2. Context Carry-Forward (what travels the whole pipeline)

These never get re-derived — set once, referenced throughout:
- **Acceptance criteria** (Stage 1) — re-verified at Stage 6 (regression) and Stage 7 (prod)
- **Impact scope** (Stage 1) → blast radius (Change Impact) → regression set (Stage 6) → consumers-to-notify (Stage 7)
- **API contract** (Stage 2) — implemented at Stage 3, contract-tested at Stage 5
- **Risk score** (Change Impact) — gates how aggressive Stage 7 rollout is

## 3. Skip / N/A Decision Rules

A stage may be N/A, but you must **document why** (silent skipping reads as "covered"):

| Stage | N/A when... | Must still verify |
|-------|-------------|-------------------|
| Design | config-only / one-line fix / no interface change | confirm no contract touched |
| Pre-Merge | trivial, fully reversible, no new logic | still run security pre-filters if input-touching |
| Test Pipeline (integration) | pure function, no external deps | document "no integration boundary" |
| Test Pipeline (acceptance) | non-user-facing internal change | still verify no acceptance scenario broke |
| Release Ops | dev/staging-only deploy, not prod | document environment |

**Rule**: if you can't articulate why a stage is N/A in one sentence, it isn't N/A — run it.

## 4. When to Use the Orchestrator vs a Single Skill

| Situation | Use |
|-----------|-----|
| "Build and ship this feature end to end" | SDLC Orchestrator |
| "Review this PR before merge" | Pre-Merge Quality (skip orchestrator) |
| "Fix this bug completely" | Bug Resolution (skip orchestrator) |
| "Just write tests for this module" | Test Pipeline or Test Strategy |
| "Is this ready to release?" | Feature Release (lighter than full orchestrator) |
| "Need to go from a spec to prod" | SDLC Orchestrator |

The orchestrator is for **net-new feature delivery**. For point tasks, the specific skill is faster.

## 5. Bug Resolution Loop (Stage 5b) Detail

When any stage finds a defect:
1. Invoke Bug Resolution Pipeline (locate → fix → review fix → verify)
2. Apply Bug Resolution's dynamic iteration policy (continue only while converging; soft ceiling 5)
3. On resolve, return to the stage that found it and re-run its gate
4. If Bug Resolution can't resolve in 3 iterations → HOLD, escalate to human

Don't let a defect silently pass — every finding either gets resolved (loop) or explicitly accepted-with-justification (documented).

## 6. Failure Modes of the Orchestrator

- ❌ Skipping stages without documenting N/A → silent coverage gaps
- ❌ Re-deriving acceptance criteria at test time → tests bias toward what was built
- ❌ Treating "deployed" as "done" → skipping Stage 6 (regression) or Stage 7 health verification
- ❌ Running Bug Resolution without Change Impact → regression scope guessed
- ❌ Big-bang release with no rollback plan (Stage 7) → "deployed and prayed"

## 7. Tracking the Pipeline

Treat the orchestrator output as a living status board. Re-run on each stage transition so the team always sees the current gate state. The pipeline-checklist.sh script prints the stage list as a trackable checklist.
