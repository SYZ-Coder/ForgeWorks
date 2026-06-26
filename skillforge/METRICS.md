# Skill Metrics Log

> Append-only log of metrics emitted by composite pipeline skills (Pre-Merge Quality, Bug Resolution, Test Pipeline, Feature Release, SDLC Orchestrator).
> Copy the `Metrics:` block from any pipeline report's `### Metrics` section and append it here (one block per run) to track trends over time.

## Why
Composite skills output one-shot reports. Without accumulation you can't see whether defect density is falling, gate pass-rate is rising, or coverage is trending up — i.e. you can't prove the skill library is improving things. This file is the accumulation layer: skills emit structured `key=value` lines, you paste them here, trends become visible.

## Format (per run)
```
## YYYY-MM-DD <skill> — <feature/bug>
- gate: PASS|BLOCK|SHIP|HOLD|RESOLVED|ACCEPTED|COMPLETE
- iterations: N
- findings_total: N  (review + edge + security combined)
- findings_critical: N
- findings_auto_fixed: N   (Pre-Merge --fix mode)
- regressions_found: N
- unit_coverage_line: X%   (Test Pipeline / Feature Release)
- unit_coverage_branch: X%
- acceptance_scenarios_pass: M / total
- integration_suites_green: K
- confidence: X/100         (Bug Resolution)
- duration_hint: <rough>   (optional)
```

Only include the keys each skill emits; omit N/A ones. Keep one block per run, newest at top.

## Trend questions this answers
- Is defect density (findings/feature) dropping over time?
- Is gate pass-rate on first run improving (less rework)?
- Is coverage trending toward targets?
- Are bugs converging faster (fewer iterations to RESOLVED)?
- Are auto-fixes (Pre-Merge --fix) catching a meaningful share of findings?

## Notes
- This is a manual append log — skills are stateless and can't write here themselves. Paste the block after each run.
- For team-wide trends, commit this file; for personal, keep it local.
- If a metric is consistently missing from a skill's output, that skill's `### Metrics` section should be extended.
