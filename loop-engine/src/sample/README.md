# Sample bug seed

Intentionally buggy code for validating `loop-engine` with `--no-dry-run`.

## Bugs planted (gold standard)

| File:line | Severity | Category | Issue |
|-----------|----------|----------|-------|
| `pay.py:12` | Critical | security | SQL injection via string concat (`"...WHERE user_id = " + str(user_id)`) |
| `pay.py:24` | Major | correctness | `amount` may be `None` → `TypeError` on `amount > 0` |
| `pay.py:30` | Minor | quality | broad `except Exception` swallows failures |

## Run

```bash
cd loop-engine

# dry_run (no key): validates orchestration only — uses mock findings, not this file
python run.py src/sample/

# real run (needs config/qa-loop.yaml agent_models + RELAY_API_KEY):
python run.py src/sample/ --no-dry-run
```

Expected on a real run: the `code-reviewer` agent's security perspective should
surface the SQL injection (Critical), correctness should surface the None-NPE
(Major), and quality should flag the broad except (Minor). The `bug-fixer`
agent should propose parameterized queries / an explicit None guard / specific
exception handling — **root-cause fixes, not symptom patches**.

Do not "fix" these bugs — they are the test target. To add more, follow the same
high-signal pattern (one clear bug per function, with a category comment).
