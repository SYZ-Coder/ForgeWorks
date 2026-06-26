---
name: Code Review Checklist
description: This skill should be used when the user asks to "review my code", "code review", "check this PR", "audit this code", "find issues", "quality check", or mentions reviewing changes, pull request review, code quality assessment, or reviewing a diff.
version: 0.1.0
---

# Code Review Checklist Skill

Systematic code review using proven quality patterns. Goal: high-signal findings only — false positives erode trust.

## Five Quality Patterns

### 1. Adversarial Verification (single-vote)
Spawn independent skeptics, each trying to **refute** a finding. Kill if majority refutes.
- Default to `refuted=true` if uncertain
- Prevents plausible-but-wrong findings surviving
- Use for: bug claims that need confirmation

### 2. Perspective-Diverse Verification
Different lenses catch failure modes redundancy cannot:
- **Correctness lens**: does it produce right results?
- **Security lens**: injection, auth, data exposure?
- **Performance lens**: complexity, memory, latency?
- **Reproducibility lens**: does it reliably trigger?
- Use for: findings that can fail in multiple ways

### 3. Judge Panel (for wide solution spaces)
Generate N independent approaches, score each, synthesize winner + graft best ideas from runners-up.
- Use for: architectural decisions, design choices
- Better than single-attempt iteration when solution space is wide

### 4. Loop-Until-Dry (unknown-size discovery)
Keep hunting until K consecutive rounds find nothing new.
- Track `seen` set, dedup before re-verifying
- Use for: exhaustive bug/issue discovery

### 5. Completeness Critic
A final pass asking: **what's missing?**
- A modality not run?
- A claim unverified?
- A source unread?
- Use as the last stage of any thorough review

## Review Dimensions

### Correctness
- [ ] Logic errors, wrong conditions, off-by-one
- [ ] Null/undefined handling
- [ ] Error paths covered
- [ ] Edge cases handled
- [ ] Race conditions / concurrency issues

### Security
- [ ] Input validation (injection prevention)
- [ ] Auth/authz checks
- [ ] Sensitive data handling (no secrets in logs)
- [ ] Dangerous operations guarded

### Quality
- [ ] DRY — duplicated logic?
- [ ] Single responsibility
- [ ] Clear naming, readable
- [ ] No dead code
- [ ] Reasonable complexity

### Conventions
- [ ] Follows project style (check CLAUDE.md / linting config)
- [ ] Naming conventions consistent
- [ ] File organization matches project

### Tests
- [ ] New behavior tested?
- [ ] Edge cases tested?
- [ ] Error paths tested?
- [ ] Tests meaningful (not just "no exception")?

## Confidence Scoring

Rate each finding 0-100, **only report ≥80**:
- **0**: false positive or pre-existing
- **25**: might be real, might not be
- **50**: real issue, but minor / nitpick
- **75**: highly confident, will hit in practice
- **100**: absolutely certain, confirmed via evidence

**Only flag issues you can validate from the diff alone** — don't speculate about context you can't see.

## Output Format

For each high-confidence finding:
- **Severity**: Critical / Major / Minor
- **Location**: `file:line`
- **Issue**: what's wrong
- **Why it matters**: concrete impact
- **Fix**: specific suggested change

For detailed pattern walkthroughs and anti-patterns to avoid, consult **`references/review-patterns.md`**.
