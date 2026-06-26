---
name: Release Ops
description: This skill should be used when the user asks to "deploy this", "release to production", "rollout", "canary release", "rollback plan", "post-deploy verification", "go-live", "ship to prod", "release checklist", "monitor after deploy", "what if it goes wrong", or mentions production rollout, staged/canary deployment, rollback strategy, post-release health checks, or operational release procedures.
version: 0.1.0
---

# Release Ops Skill

The operational half of shipping: from "code passed Feature Release" to "live in production and verified healthy." Feature Release answers "can we ship?" — this skill answers "how do we ship safely, and how do we know it's healthy after?" Eliminates "deployed and hoped."

## Core Principle: Ship Safely, Verify Alive, Plan to Undo

Every release must have: a **staged rollout** (not big-bang), **post-deploy health verification** (golden signals), and a **rollback plan decided before deploy** (you can't think clearly during an incident). If you can't roll it back, you can't safely ship it.

## Methodology

### Step 1: Pre-Deploy Readiness (carry-forward)
Confirm from prior stages:
- Feature Release gave **SHIP** decision (all 6 quality gates passed)
- Regression Acceptance gave **ACCEPTED** (no regressions)
- Change Impact Analysis risk score + consumers-to-notify list
- If any missing → don't deploy, go back

### Step 2: Rollback Plan (decide BEFORE deploy)
- How do we undo this? (revert commit / redeploy previous version / feature flag off)
- Is the change reversible? (data migrations may not be — see expand-then-contract)
- What's the rollback trigger? (define the metric threshold, not "if it feels bad")
- Who has authority to roll back? (don't require a meeting during an incident)
- **If no clean rollback path exists → don't ship, or use a feature flag**

### Step 3: Staged Rollout Strategy
Choose and execute a rollout:
- **Feature flag** (off→on): safest — decouple deploy from release; can toggle off instantly
- **Canary**: deploy to a small % of traffic, watch, then increase (1% → 10% → 50% → 100%)
- **Staged (ring)**: internal → beta → production
- **Mobile (Android/iOS)**: Play staged rollout / iOS phased release / TestFlight; you cannot un-ship a version, so feature flags become your primary rollback lever — see Mobile Release Appendix
- **Blue/green**: deploy to idle env, switch traffic, keep old as instant rollback
- **Big-bang**: avoid unless change is trivial and fully reversible
- Define **hold gates** between stages: what metrics must look healthy before increasing rollout?

### Step 4: Monitoring & Alerts (before traffic)
- **Golden signals** instrumented for the change: latency, traffic, errors, saturation
- Alerts set with the rollback-trigger thresholds (from Step 2)
- Dashboards open / on-call notified
- Logging at the right level (not too verbose, not silent on errors)
- If monitoring isn't ready → **deploy blocked** (you can't verify health without it)

### Step 5: Deploy
- Execute the rollout per Step 3's strategy
- Between stages: check the hold-gate metrics
- If any gate fails → pause, investigate, or roll back

### Step 6: Post-Deploy Health Verification
Watch golden signals after traffic hits:
- **Latency**: no degradation beyond baseline
- **Errors**: error rate within normal band (no new error spikes)
- **Traffic**: expected volume reaching the new code
- **Saturation**: resource usage (CPU/mem/connections) healthy
- **Business metrics**: the feature's KPI behaving as expected (conversions, success rate)
- Smoke the critical user paths (reuse Regression Acceptance's smoke set)
- Verify against the acceptance criteria in production (where feasible)

### Step 7: Rollback Decision (if unhealthy)
Trigger rollback when:
- Error rate exceeds the defined threshold
- Latency degrades beyond tolerance
- Business KPIs move the wrong way
- Any P0 incident symptom
- Execute the pre-decided rollback plan → verify rollback worked → begin post-mortem

### Step 8: Communicate & Document
- Notify consumers (from Change Impact Analysis) that the release went out
- Publish changelog (auto-generate from conventional commits)
- Schedule post-mortem if rolled back or if incidents occurred

## Output Format
```
## Release Ops
### Readiness: [Feature Release SHIP + Regression ACCEPTED + Impact score]
### Rollback Plan: [method + trigger threshold + owner]
### Rollout Strategy: [flag/canary/staged/blue-green + stage gates]
### Monitoring: [golden signals instrumented + alerts set]
### Deploy: [stage-by-stage, gates checked]
### Post-Deploy Health: [latency/traffic/errors/saturation + KPIs]
### Outcome: [RELEASED ✅ | ROLLED BACK — reason + post-mortem scheduled]
```

## Gate
"Released" only when: rollout reached 100% (or target) AND golden signals stable AND business KPIs on track. Any red signal during rollout → pause/rollback.

## Integration Points
- **Feature Release**: provides the SHIP decision this skill consumes
- **Regression Acceptance**: provides the smoke set reused post-deploy
- **Change Impact Analysis**: provides consumers-to-notify + risk score for rollout sizing

## Pitfalls
- ❌ Big-bang deploy without a rollback plan — "deployed and prayed"
- ❌ Deciding rollback criteria during the incident — you won't think clearly then
- ❌ Deploying without monitoring ready — you can't verify health, so you can't safely ship
- ❌ Ignoring business KPIs (only watching infra metrics) — "servers green but conversions dropped"
- ❌ Treating "deployed" as "done" — post-deploy verification is the actual completion

## Resources

For rollout strategy comparison, golden-signal baselines, rollback decision matrices, and changelog templates, consult **`references/release-runbook.md`**.
For **mobile (Android/iOS) releases** — staged rollout via Play phased release / TestFlight, the 3-tier rollback (feature flag → halt → hotfix), mobile golden signals, force-update & compatibility — consult the **Mobile Release Appendix** (Section 9) in `references/release-runbook.md`. Mobile cannot un-ship a version, so feature flags become your primary rollback lever.
For generating a changelog from conventional commits, use **`scripts/generate-changelog.sh`**.
