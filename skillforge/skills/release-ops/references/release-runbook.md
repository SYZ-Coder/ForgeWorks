# Release Runbook

Deep reference for the Release Ops skill: rollout strategy comparison, golden signals, rollback decision matrix, post-deploy verification, changelog template.

## 1. Rollout Strategy Comparison

| Strategy | Safety | Speed | Rollback | When to use |
|----------|--------|-------|----------|-------------|
| Feature flag | Highest | Slow deploy, instant toggle | Toggle off | Any change you want to decouple from deploy; risky changes |
| Canary | High | Medium | Reduce % or revert | Traffic-serving changes; need real-traffic signal |
| Staged (ring) | High | Slow | Stop ring / revert | Multi-tenant; gradual audience expansion |
| Blue/green | High | Fast switch | Switch back | Stateless services; need instant rollback |
| Big-bang | Lowest | Fast | Revert only | Trivial, fully reversible changes only |

### Canary stage gates (typical)
1% → watch 5-15min → 10% → watch → 50% → watch → 100%
Define what "watch" checks at each gate (golden signals + KPI). If red → hold or rollback.

## 2. Golden Signals (post-deploy health)

| Signal | What to watch | Red flag |
|--------|---------------|----------|
| **Latency** | p50, p95, p99 vs baseline | p99 > 2× baseline, or new slow path |
| **Traffic** | request volume reaching new code | much lower than expected (routing issue) |
| **Errors** | error rate / status 5xx / exceptions | any sustained error spike |
| **Saturation** | CPU, memory, connections, queue depth | approaching limits, growth trend |

Plus **business KPIs** specific to the feature:
- Conversion rate, success rate, completion rate
- Revenue/transaction count (for commerce)
- Signups/retention (for growth features)

A release can be infra-green but business-red — always watch both.

## 3. Rollback Decision Matrix

| Symptom | Severity | Action |
|---------|----------|--------|
| Error rate > threshold (sustained) | P0 | Rollback now |
| p99 latency > 2× baseline | P1 | Pause rollout, investigate |
| Business KPI moved wrong way | P0/P1 | Rollback or pause |
| Saturation climbing toward limit | P1 | Pause, scale or rollback |
| Single-user-reported issue, metrics green | P2 | Investigate, don't rollback yet |
| Everything green, expected behavior | — | Continue rollout |

**Rule**: when in doubt during an incident, rollback first, investigate after. Rolling back a healthy release costs minutes; shipping a broken one costs hours.

## 4. Rollback Plan Template (fill BEFORE deploy)

```
### Rollback Plan
- Method: [feature flag off / redeploy previous version / revert commit / blue-green switch]
- Reversibility: [fully reversible / data-migration-irreversible — see notes]
- Trigger: [metric + threshold that triggers rollback]
  - Error rate > X% sustained Y min
  - p99 latency > Z ms
  - Business KPI drop > W%
- Owner: [who can execute rollback without further approval]
- Estimated time to rollback: [N min]
- Verification of rollback: [how we confirm we're back on old version + healthy]
- Data considerations: [any migration that can't be auto-rolled back — manual steps]
```

If you cannot fill "Method" with a concrete, tested mechanism → **do not deploy**.

## 5. Irreversible Changes (special handling)

Data migrations and schema changes may not be reversible:
- Use **expand-then-contract**: deploy additive change first (reversible), migrate data, then later remove old (separate release)
- For destructive migrations: back up data, test the down-migration in staging, document manual recovery
- Feature-flag destructive behavior so it can be disabled without redeploy

If a change is truly irreversible and high-risk → require explicit sign-off, not just a SHIP gate.

## 6. Pre-Deploy Readiness Checklist

- [ ] Feature Release: SHIP
- [ ] Regression Acceptance: ACCEPTED
- [ ] Change Impact Analysis: risk score + consumers-to-notify captured
- [ ] Rollback plan filled and tested (in staging if possible)
- [ ] Monitoring: golden signals instrumented, dashboards ready
- [ ] Alerts: set with rollback thresholds, on-call aware
- [ ] Changelog drafted (from conventional commits)
- [ ] Consumers notified of upcoming release (if external)
- [ ] Off-peak deploy window chosen (if applicable)
- [ ] No conflicting changes deploying simultaneously

## 7. Post-Deploy Verification Checklist

- [ ] Rollout reached target % (or 100%)
- [ ] Latency within baseline band
- [ ] Error rate normal (no new spikes)
- [ ] Traffic reaching new code as expected
- [ ] Saturation healthy
- [ ] Business KPIs on track
- [ ] Critical user paths smoke-tested in prod
- [ ] Acceptance criteria verifiable in prod (where feasible) — passing
- [ ] Changelog published
- [ ] Consumers notified of completion
- [ ] (If incident) post-mortem scheduled

## 8. Changelog Template (from conventional commits)

```markdown
## [vX.Y.Z] — YYYY-MM-DD

### Added
- feat: <summary of new features>

### Changed
- <behavior changes, with migration notes if breaking>

### Fixed
- fix: <bug fixes>

### Breaking
- ⚠️ <breaking changes + migration guide>
```

Generate from conventional commits; group by type. Breaking changes get explicit call-outs.

---

## 9. Mobile Release Appendix (Android / iOS)

Mobile releases are fundamentally different from server releases: **you cannot roll traffic back — you can only ship a new version that users must download**, and the store adds latency + review. Adapt every Release Ops step to this constraint.

### Why mobile differs (the core shift)
- **No instant rollback**: unlike canary/blue-green on servers, a shipped mobile version is permanent for users who installed it. "Rollback" = ship a new hotfix build and wait for adoption.
- **Store review latency**: iOS App Store review (hours–days, sometimes rejected). Android Play is faster but still gated.
- **Adoption is gradual & involuntary**: users update on their own schedule; old versions persist for months. You live with a long tail of old versions.
- **Server-driven UI / feature flags are your real rollback lever**: ship code gated off, toggle server-side — instant "rollback" without a new build.
- **Data migrations are one-way**: a shipped migration that ran on-device can't be un-run for users who already ran it.

### Rollout strategy mapping (mobile)
| Server strategy | Mobile equivalent |
|----------------|------------------|
| Feature flag (off→on) | **Remote config / feature flag** — the primary mobile rollback lever; gate new code behind a server-controlled flag |
| Canary | **Play staged rollout (1%→10%→50%→100%)** / **TestFlight + phased release** |
| Staged (ring) | Internal testing → closed track → open track → production |
| Blue/green | N/A (can't run two versions server-side for mobile) — use feature flags instead |
| Big-bang | Production release to 100% — avoid unless trivial |

### Rollback plan (mobile-specific)
Since you can't un-ship, "rollback" has 3 tiers — pick the fastest that works:
1. **Feature flag off** (instant, ~minutes): the change was behind a remote flag → toggle off server-side. **Design for this** whenever the change is risky.
2. **Roll back the rollout percentage**: Play — pause/halt staged rollout at current %, fix, resume; iOS — halt phased release (stops new installs, doesn't affect already-updated users).
3. **Ship a hotfix build** (hours–days): the only way to fix users who already installed a broken version. Requires a new store submission + review.

Fill the rollback plan BEFORE release:
```
### Mobile Rollback Plan
- Tier 1 (instant): feature flag <name> → server toggle off (<5 min)
- Tier 2 (halt rollout): Play console "halt" / App Store "halt phased release"
- Tier 3 (hotfix): new build vNext, expedited review
- Trigger: crash rate > X% / ANR > Y% / key flow success < Z% (define the metric + threshold)
- Owner: <who can toggle the flag without approval>
- Already-installed users affected by Tier 3: how do we reach them? (force-update? in-app banner?)
```
**If no Tier 1 (feature flag) exists for a risky change → don't release.** The cost of a broken shipped build is paid in days, not minutes.

### Staged rollout (Android Play Console)
- Production → Create release → set rollout % (1 → 10 → 20 → 50 → 100)
- Hold gates between stages (see golden signals below)
- **Halt** pauses new installs instantly; already-updated users stay on the new version
- Crash rate tooling: Play Vitals (ANR, crash clusters by version) — watch the new version's crash% vs previous baseline

### Phased release (iOS App Store)
- Phased release spreads an update over 7 days (1%/2%/5%/10%/20%/50%/100% per day)
- Can halt once started (stops further rollout; already-updated users keep it)
- TestFlight before production: internal testing → external testing (up to 10k testers) → App Store review
- Crash tooling: Xcode Crashes Organizer; metric monitoring via App Store Connect

### Monitoring: mobile golden signals (adapted)
Mobile golden signals differ from server (you can't see server-side only):
| Signal | What to watch | Red flag |
|--------|---------------|----------|
| **Crash rate** | new-version crash% vs baseline (Play Vitals / Xcode Organizer) | crash% > 2× previous version, or > 1% session crash |
| **ANR / hangs** (Android) | ANR rate per version | sustained ANR spike |
| **Adoption** | % of active users on new version | stuck < expected (rollout stalled) |
| **Key flow success** | login/checkout/payment success rate (via analytics SDK) | drop beyond tolerance |
| **Network/API errors** | client-reported error rate for the endpoints the release touches | new error pattern |

### Force-update & compatibility (mobile-specific)
- **Min-version gating**: server returns a "force update" flag for clients below a minimum supported version — your safety net for shipping a breaking change (you can require users to update before the app works)
- **Backward compatibility**: the server must still serve old-client API versions during the adoption tail (weeks–months). Breaking API changes need expand-then-contract, not hard cutover.
- **OS version matrix**: test across the OS versions you support; a new OS can break an existing build.

### Mobile release checklist (extends the base checklist)
- [ ] Feature flag(s) in place for risky changes (Tier 1 rollback ready)
- [ ] Min-version gating configured if breaking change
- [ ] Tested on lowest supported OS version (Android + iOS)
- [ ] Crash/ANR baseline captured for comparison
- [ ] TestFlight internal + external tested
- [ ] Play internal track tested
- [ ] Store metadata (release notes, screenshots) updated
- [ ] Phased/staged rollout % set (not 100% on day 1 unless trivial)
- [ ] Analytics events for the new feature verified firing
- [ ] Server backward compatibility for old-client API calls confirmed
- [ ] Rollback tiers documented; trigger thresholds defined
- [ ] Force-update path tested (if used)

### Mobile post-deploy verification
- Watch crash% / ANR for 24–72h (mobile issues surface slower than server — users update over days)
- Watch key-flow success rate via analytics, not just crash-free sessions
- Monitor server-side: error rate from old-client API calls (did you break them?)
- If crash% exceeds threshold → halt rollout + toggle feature flag off + prepare hotfix
- Track adoption curve: is the new version reaching users? Stalled rollout may indicate store/flag issues

### Pitfalls specific to mobile
- ❌ Releasing to 100% on day 1 — no staged rollout = no safety net; a crash affects everyone immediately
- ❌ No feature flag on a risky change — your only rollback is a multi-day hotfix
- ❌ Hard API cutover — old-client users break instantly; the adoption tail is long
- ❌ Untested on lowest supported OS — a new API call crashes on older devices
- ❌ Treating "released" as "done" — mobile issues surface over days; the 72h post-deploy window is part of the release
- ❌ Forgetting the adoption tail — you support old versions for months; plan compatibility, not just the launch

