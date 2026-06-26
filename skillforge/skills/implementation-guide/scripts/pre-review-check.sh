#!/bin/bash
# pre-review-check.sh - Run tests + lint + type-check before requesting review
# Usage: bash ${CLAUDE_SKILL_DIR}/scripts/pre-review-check.sh [target_dir]
# Mirrors the shared run-tests.sh (from Test Strategy) and adds lint/type gates.
set -uo pipefail

TARGET_DIR="${1:-.}"
cd "$TARGET_DIR"

echo "=== Pre-Review Self-Check ==="
FAIL=0

echo ""
echo "--- Tests ---"
if [[ -f "package.json" ]]; then
  if grep -q '"test"[[:space:]]*:' package.json; then
    npm test 2>&1 | tail -15 || { echo "TESTS FAILED"; FAIL=1; }
  else
    echo "No test script in package.json — cannot verify tests (BLOCKED)"
    FAIL=1
  fi
elif [[ -f "pom.xml" ]]; then
  mvn test 2>&1 | tail -15 || { echo "TESTS FAILED"; FAIL=1; }
elif [[ -f "build.gradle" ]] || [[ -f "build.gradle.kts" ]]; then
  (gradle test 2>&1 || ./gradlew test 2>&1) | tail -15 || { echo "TESTS FAILED"; FAIL=1; }
elif [[ -f "Package.swift" ]]; then
  swift test 2>&1 | tail -15 || { echo "TESTS FAILED"; FAIL=1; }
elif find . -maxdepth 2 \( -name "*.xcodeproj" -o -name "*.xcworkspace" \) 2>/dev/null | grep -q .; then
  echo "Xcode project detected — run: xcodebuild test -scheme <Scheme> -destination 'platform=iOS Simulator,name=iPhone 15'"
  echo "cannot auto-verify tests (BLOCKED)"
  FAIL=1
elif [[ -f "Cargo.toml" ]]; then
  cargo test 2>&1 | tail -15 || { echo "TESTS FAILED"; FAIL=1; }
elif [[ -f "go.mod" ]]; then
  go test ./... 2>&1 | tail -15 || { echo "TESTS FAILED"; FAIL=1; }
elif [[ -f "pyproject.toml" ]] || [[ -f "setup.py" ]]; then
  (python -m pytest 2>&1 || pytest 2>&1) | tail -15 || { echo "TESTS FAILED"; FAIL=1; }
else
  echo "No recognized test runner — cannot verify tests"
  FAIL=1
fi

echo ""
echo "--- Lint / Type-check (best-effort) ---"
if [[ -f "package.json" ]]; then
  if grep -q '"lint"[[:space:]]*:' package.json; then
    npm run lint 2>&1 | tail -10 || { echo "LINT FAILED"; FAIL=1; }
  else
    echo "no lint script"
  fi
  if [[ -f "tsconfig.json" ]]; then
    npx tsc --noEmit 2>&1 | tail -10 || { echo "TYPE-CHECK FAILED"; FAIL=1; }
  fi
elif [[ -f "pyproject.toml" ]] || [[ -f ".flake8" ]] || [[ -f "setup.cfg" ]]; then
  (flake8 . 2>&1 || ruff check . 2>&1) | tail -10 || { echo "LINT FAILED"; FAIL=1; }
elif [[ -f "go.mod" ]]; then
  (gofmt -l . 2>/dev/null | grep -q . && { echo "GOFMT issues"; FAIL=1; }) || echo "gofmt clean"
fi

echo ""
if [[ "$FAIL" -eq 0 ]]; then
  echo "RESULT: ALL GREEN — ready for review"
  exit 0
else
  echo "RESULT: BLOCKED — fix failures before review"
  exit 1
fi
