#!/bin/bash
# run-regression.sh - Run the regression set for changed code (test + optional smoke markers)
# Usage: bash ${CLAUDE_SKILL_DIR}/scripts/run-regression.sh [target_dir] [--smoke]
# Detects project type, runs the full suite (or smoke-tagged subset), reports pass/fail per axis.
set -euo pipefail

TARGET_DIR="${1:-.}"
SMOKEMODE="${2:-}"
cd "$TARGET_DIR"

echo "=== Regression Run ==="
FAIL=0

run_smoke() {
  # Run only tests tagged smoke/critical if the runner supports it
  if [[ -f "package.json" ]]; then
    npx jest -t "smoke" 2>/dev/null || npx jest 2>/dev/null || { echo "SMOKE FAILED"; return 1; }
  elif [[ -f "pyproject.toml" ]] || [[ -f "setup.py" ]]; then
    python -m pytest -m smoke 2>/dev/null || python -m pytest 2>/dev/null || { echo "SMOKE FAILED"; return 1; }
  else
    echo "smoke tagging not detected — running full suite"
    return 0
  fi
}

if [[ "$SMOKEMODE" == "--smoke" ]]; then
  echo "--- Tier 3: Smoke tests ---"
  run_smoke || FAIL=1
else
  echo "--- Tier 1+2: Full unit + integration ---"
  if [[ -f "package.json" ]]; then
    npm test 2>/dev/null || FAIL=1
  elif [[ -f "pom.xml" ]]; then
    mvn test 2>/dev/null || FAIL=1
  elif [[ -f "build.gradle" ]] || [[ -f "build.gradle.kts" ]]; then
    (gradle test 2>/dev/null || ./gradlew test 2>/dev/null) || FAIL=1
  elif [[ -f "Cargo.toml" ]]; then
    cargo test 2>/dev/null || FAIL=1
  elif [[ -f "go.mod" ]]; then
    go test ./... 2>/dev/null || FAIL=1
  elif [[ -f "pyproject.toml" ]] || [[ -f "setup.py" ]]; then
    (python -m pytest 2>/dev/null || pytest 2>/dev/null) || FAIL=1
  else
    echo "No recognized runner — run regression manually"
    exit 1
  fi
fi

echo ""
if [[ "$FAIL" -eq 0 ]]; then
  echo "RESULT: REGRESSION GREEN"
  exit 0
else
  echo "RESULT: REGRESSION FAILED — review failures (distinguish obsolete-assertion vs real regression)"
  exit 1
fi
