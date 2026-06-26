---
name: Bug Hunting
description: This skill should be used when the user asks to "fix a bug", "debug an error", "trace a crash", "find root cause", "why does this fail", "null pointer", "race condition", "memory leak", or mentions debugging, error tracing, exception handling, or unexpected behavior in code.
version: 0.1.0
---

# Bug Hunting Skill

Systematic bug hunting methodology: reproduce → trace → root-cause → fix → verify.

## Methodology

### Step 1: Reproduce
- Obtain exact error message or stack trace
- Identify reproduction conditions (environment, inputs, state, timing)
- Confirm reproducibility — one-time flukes need different handling

### Step 2: Trace (reverse call chain)
- Start from the **error manifestation point** (file:line)
- Follow call chain **backward** to origin
- Trace the **data flow** that creates the problematic state
- Map **all** code paths that could trigger the same error

### Step 3: Root Cause (not symptom)
- Ask: what **invariant** is broken? what **assumption** is violated?
- Assess confidence 0-100:
  - 0 = speculative, no evidence
  - 50 = possible but unverified
  - 80 = strong evidence from code
  - 100 = can demonstrate exact reproduction
- Find **ALL** edge cases and hidden triggers — fixing only the symptom guarantees recurrence

### Step 4: Fix the root cause
- Fix the fundamental reason, not the symptom
- Ensure the fix addresses **all** identified triggers
- Keep it minimal and targeted (no over-engineering)

### Step 5: Verify
- Run existing tests to confirm no regressions
- Verify the fix handles all edge cases
- Check alternative trigger paths are also addressed

## Bug Pattern Catalog

For the full 30+ pattern catalog (null/undefined, race conditions, memory issues, logic errors, error handling failures, input validation, state management), consult **`references/bug-patterns.md`**.
For language-specific debugging strategies (JS/Python/Java/Rust/Go/C++), consult **`references/debug-strategies.md`**.
For automated error tracing, use **`scripts/trace-error.sh`**.

## Output Guidelines

- Always include `file:line` references for findings
- Categorize bugs by severity: Critical (crash/data loss), Major (wrong behavior), Minor (edge case)
- Provide confidence scores for root cause analysis
- Suggest minimal, targeted fixes that address the root cause
