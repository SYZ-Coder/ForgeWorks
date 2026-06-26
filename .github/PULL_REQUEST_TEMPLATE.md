## What & why
<!-- What does this PR change and why? -->

## Real vs reference path
- [ ] Touches real code paths
- [ ] Touches/upgrades a reference/placeholder implementation (specify which):
<!-- If upgrading a placeholder (prompt-hook, compaction, ModelAdapter...), was an issue opened to align first? -->

## Changes
-

## Tests
- [ ] `python -m pytest tests/ -q` passes (15+)
- [ ] `python run.py src/sample/` dry_run still exits 0
- [ ] New test(s) added for pure-logic behavior
- [ ] (LLM behavior) added a runnable `experiment/` script, not a unit test

## Checklist
- [ ] No hardcoded API keys or model IDs (all via `${VAR}` + yaml `agent_models`)
- [ ] No auto-merge/commit/push behavior introduced
- [ ] loop-engine still runs with zero skillforge dependency (silent fallback intact)
- [ ] No default-permission widening (default-deny preserved)
- [ ] Docs updated where relevant
