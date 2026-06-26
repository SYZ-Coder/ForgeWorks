---
name: Pre-Merge Quality Pipeline
description: This skill should be used when the user asks to "review before merge", "pre-merge check", "submit check", "quality gate", "before I merge this PR", "ready to merge", "final check before commit", "fix and merge", "auto-fix and review", or wants a combined review-edge-hunt-security pipeline run on a code change before merging. Supports fix mode to apply safe mechanical fixes and re-verify.
version: 0.1.0
---

# Pre-Merge Quality Pipeline

A **combined** pipeline skill that runs three dependent stages in order on a code change before merging. Eliminates the need to manually invoke each skill — one trigger walks the full chain.

> **Atomic skills used (do NOT modify them)**: Code Review Checklist → Edge Case Hunting → Security Patterns

## Why Combined
These three stages have a natural dependency: you must first **find issues** (review), then **find boundary gaps** (edge hunt), then **scan for vulnerabilities** (security). Running them together on the same change gives a complete quality picture in one pass, with shared context (findings carry forward).

## Pipeline (ordered, dependent stages)

### Stage 1: Code Review Checklist
- **Goal**: find high-confidence (≥80) issues in the diff
- **Invoke**: Code Review Checklist skill
- **Focus**: correctness, null handling, logic errors, races, DRY, dead code
- **Output**: `findings[]` = `{severity, file:line, category, issue, impact, fix_hint}`
- **Gate**: list all Critical issues before proceeding

### Stage 2: Edge Case Hunting
- **Depends on**: Stage 1's risk surface (areas touched = areas needing boundary checks)
- **Goal**: find boundary/exception scenarios the change may have missed
- **Invoke**: Edge Case Hunting skill
- **Focus**: numeric/string/concurrency/time/external-dependency edges on the changed code
- **Output**: `edge_gaps[]` = `{scenario, impact, test_suggestion, priority}`
- **Merge**: critical edge gaps become additional findings

### Stage 3: Security Patterns
- **Depends on**: Stage 1's change scope + Stage 2's input boundaries
- **Goal**: scan for injection/auth/data-exposure vulnerabilities
- **Invoke**: Security Patterns skill
- **Focus**: 9 pattern pre-filters + OWASP classes on changed lines
- **Output**: `security_findings[]` = `{severity, file:line, vuln_class, vector, fix}`
- **Note**: security findings always Critical/High — block merge if present

## Quality Gate (merge decision)
Merge allowed only if ALL pass:
- No open Critical issues (any stage)
- No High security findings
- Edge case gaps at least documented (P0 ones must have tests)

## Fix Mode (`--fix`)

By default this pipeline is **finding-only**. When invoked in fix mode (`--fix`, or the user says "fix and merge" / "auto-fix what's safe"), after Stage 3 it applies safe auto-fixes, then **re-runs the gate** to verify the fix worked and introduced no new issue.

### What may be auto-fixed (safe, mechanical, unambiguous)
- Add missing null/undefined guards (e.g., `if x == nil { return ErrInvalid }`)
- Convert string-concatenated queries → parameterized queries
- Escape user input before render (innerHTML → textContent)
- Remove leftover debug logs / commented-out code
- Add explicit error returns instead of swallowed/empty catches
- Replace weak crypto (MD5/SHA1 password hashing) → bcrypt/argon2

### What must NOT be auto-fixed (needs human judgment)
- Architectural / design-level findings (coupling, missing ADR) → route to Design & API Design
- Security findings requiring threat-model judgment (authz redesign, SSRF allowlist) → flag for human
- Logic errors where the correct behavior is ambiguous → ask, don't guess
- Anything touching money / auth / data-integrity without a clear single correct fix
- Edge-case gaps (those need **tests added**, not code changed)

### Fix loop
1. Apply only the safe fixes above, one commit each (Conventional Commits: `fix:`)
2. **Re-run the full pipeline** (Stage 1 → 2 → 3) on the now-updated diff
3. Gate re-evaluated on the post-fix state:
   - If green → PASS (note: "X issues auto-fixed, re-verified clean")
   - If findings remain (the ones not safe to auto-fix) → still BLOCK, list the human-required findings
4. Cap at 2 fix iterations — if a fix introduces a new issue, stop and report

### Output in fix mode
```
## Pre-Merge Quality Report (fix mode)
### Stage 1 — Review: [N critical, M major]
### Stage 2 — Edge Cases: [K gaps, L P0]
### Stage 3 — Security: [clean | N vulnerabilities]
### Auto-fixes applied: [list, e.g., "parameterized query at file:line", "added null guard at file:line"]
### Re-verify (post-fix): [clean | K remaining human-required findings]
### Gate: [PASS — auto-fixed + re-verified | BLOCK — human-required findings: ...]
```

## Output Format
```
## Pre-Merge Quality Report
### Stage 1 — Review: [N critical, M major]
### Stage 2 — Edge Cases: [K gaps, L P0]
### Stage 3 — Security: [clean | N vulnerabilities]
### Gate: [PASS | BLOCK — reasons]

### Metrics
- gate: PASS|BLOCK
- findings_total: <review+edge+security>
- findings_critical: N
- findings_auto_fixed: N   (only in --fix mode)
- iterations: N            (1 default; 2 if a fix needed re-verify)
```

Append the `### Metrics` block to `skillforge/METRICS.md` to track gate pass-rate and defect density over time.

## Notes
- Run on `git diff` scope (changed files only) — not the whole repo
- If Stage 1 finds no Critical, still run Stage 2 & 3 (they catch different issues)
- Default = finding only. `--fix` applies safe mechanical fixes + re-verifies; it never auto-fixes architectural/security-judgment findings — those are flagged for human review
