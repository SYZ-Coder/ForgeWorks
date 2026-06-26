---
name: Edge Case Hunting
description: This skill should be used when the user asks to "find edge cases", "check boundary conditions", "what could go wrong", "find missing test scenarios", "hunt for corner cases", "stress test", "race conditions", or needs to identify testing gaps and unusual scenarios in code.
version: 0.1.0
---

# Edge Case Hunting Skill

Find hidden boundary conditions, race conditions, and scenarios that tests commonly miss. Be thorough, be skeptical, and never let an unusual scenario slip through.

## Hunting Process

### 1. Boundary Analysis
- **Zero/empty/null/undefined/None**: the most common edge case
- **Maximum/minimum values**: integer bounds, array sizes, string lengths
- **Negative numbers**: where applicable (indices, amounts)
- **Overflow/underflow**: exceeding type bounds
- **Off-by-one**: boundary ± 1
- **Unicode/special characters**: encoding, combining chars, RTL, emoji
- **Very large inputs**: stack overflow, OOM, timeout

### 2. State Transition Edge Cases
- **Before/after transitions**: state at transition boundaries
- **Concurrent state modifications**: two writers racing
- **Interrupted transitions**: partial state (crash mid-operation)
- **Circular state dependencies**: state referencing itself
- **Re-entrant calls**: operation invoked during its own execution

### 3. Environmental Conditions
- **Timing**: delays, timeouts, race conditions, clock skew
- **Scale**: very large inputs, many concurrent requests, deep recursion
- **Locale**: different regions, encodings, timezones, number formats
- **Platform**: OS differences, file system quirks, endianness
- **Network**: partition, latency, packet loss, duplicate packets
- **Resource limits**: disk full, out of memory, too many open files

### 4. Hidden Assumptions
- Assumptions about input **format/structure** (JSON shape, encoding)
- Assumptions about external service **behavior** (always responds, never null)
- Assumptions about **ordering/sequence** (messages arrive in order)
- Assumptions about **resource availability** (memory, disk, connections)
- Assumptions about **concurrency** (single-threaded access)

### 5. Cross-cutting Concerns
- **Security**: injection, XSS, CSRF, SSRF edge cases
- **Performance**: load edge cases, resource exhaustion, algorithmic complexity attacks
- **Compatibility**: version differences, backward compatibility, schema evolution

## Output Format

For each edge case found, provide:
- **Scenario**: what unusual input/condition
- **Current Coverage**: is it tested? (Yes/No/Partial)
- **Impact**: what would happen if it occurs (crash / wrong result / data loss / DoS)
- **Test Suggestion**: specific test to add
- **Priority**: P0 (crash/data loss) / P1 (wrong behavior) / P2 (minor)

## Pattern Reference

For the full checklist of edge case categories with examples, consult **`references/edge-case-checklist.md`**.
