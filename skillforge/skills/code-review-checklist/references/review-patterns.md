# Code Review Patterns — Detailed Walkthroughs

## Anti-Patterns to Avoid (False Positives Erode Trust)

### Pre-existing Issues
Don't flag issues that existed before this change — focus on **what's new**.
- Check `git blame` / diff to confirm the issue is introduced by this change
- Pre-existing problems belong in a separate cleanup, not blocking this PR

### Pedantic Nitpicks
A senior engineer would not flag:
- Pure style preferences (unless in project guidelines)
- Subjective "I would have done X" suggestions
- Issues a linter/formatter will catch (don't run linter to verify)

### Speculation
Don't flag issues you **cannot validate from the diff alone**:
- "This might fail if X" — only if you can show X happens
- "Potential issue depending on inputs" — only if you can name the input
- "Could be a security risk" — only with a concrete vector

## The Adversarial Verify Pattern (deep dive)

When you find a potential bug:
1. State the claim precisely: "function `parseAmount` returns NaN for empty string"
2. Spawn 3 independent skeptics, each prompted to **refute** the claim
3. Default each skeptic to `refuted=true` if uncertain
4. Finding survives only if ≥2 of 3 cannot refute it

```
Claim: parseAmount("") returns NaN
Skeptic 1 (correctness): Tried to trace — actually returns 0 because of `|| 0`. REFUTED.
Skeptic 2 (correctness): Confirmed, reads as NaN without guard. NOT REFUTED.
Skeptic 3 (reproducibility): Empty string always parsed, reliably NaN. NOT REFUTED.
Verdict: 2/3 not refuted → SURVIVES → report it.
```

## The Perspective-Diverse Pattern (deep dive)

For findings that can fail in multiple ways, assign distinct lenses:
- **Correctness lens**: is the logic sound?
- **Security lens**: does it leak/allow/inject?
- **Performance lens**: O(n²) in a loop? memory grow?
- **Reproducibility lens**: reliably trigger, or rare race?

Redundancy (N identical reviewers) misses failure modes diversity catches.

## The Judge Panel Pattern (deep dive)

For wide solution spaces (architecture, API design):
1. Generate 3 independent approaches with different priorities:
   - Approach A: minimal change, maximum reuse
   - Approach B: clean architecture, maintainability first
   - Approach C: pragmatic balance
2. Score each with parallel judges
3. Synthesize: take the winner, graft the best ideas from runners-up

## The Loop-Until-Dry Pattern (deep dive)

For exhaustive bug/issue discovery:
```
seen = set()
dry = 0
while dry < 2:
    found = hunt_for_issues()
    fresh = [f for f in found if key(f) not in seen]
    if not fresh:
        dry += 1   # no new findings this round
        continue
    dry = 0
    seen.update(key(f) for f in fresh)
    verify_and_report(fresh)
```
Dedup against `seen`, not against `confirmed` — otherwise rejected findings reappear every round and it never converges.

## The Completeness Critic Pattern (deep dive)

After all other review passes, run a final critic that asks:
- Did I review **all** changed files? (no skipped hunks)
- Did I verify claims against **actual code**, not assume?
- Is there a **dimension** I didn't run? (security? perf? tests?)
- Is there an **edge case** class I didn't consider? (concurrency? scale?)

What it finds becomes the next round of review.

## High-Signal Reporting

**Do report** (high confidence, real impact):
- Code that won't compile/parse/run
- Logic that definitely produces wrong results
- Clear security vulnerabilities with concrete vector
- Explicit CLAUDE.md / guideline violations (quote the exact rule)

**Don't report** (low signal, erodes trust):
- Code style subjective preferences
- Potential issues you can't validate
- General "should add tests" without specifying what
- Pre-existing issues unrelated to the change
