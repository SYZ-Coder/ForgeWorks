#!/bin/bash
# analyze-coverage.sh - Detect project type and run coverage analysis
# Usage: bash ${CLAUDE_SKILL_DIR}/scripts/analyze-coverage.sh [target_directory]
set -uo pipefail

TARGET_DIR="${1:-.}"
cd "$TARGET_DIR"

echo "=== Coverage Analysis ==="

if [[ -f "package.json" ]]; then
  echo "--- Node.js/Jest Coverage ---"
  if grep -q '"jest"' package.json 2>/dev/null; then
    npx jest --coverage --coverageReporters=text --coverageReporters=text-summary 2>&1 || echo "Jest coverage not available"
  else
    echo "No Jest detected — cannot collect coverage"
  fi
elif [[ -f "pom.xml" ]]; then
  echo "--- Maven/JaCoCo Coverage ---"
  mvn test jacoco:report 2>&1 || echo "JaCoCo report not available"
elif [[ -f "Cargo.toml" ]]; then
  echo "--- Rust/tarpaulin Coverage ---"
  cargo tarpaulin --out Stdout 2>&1 || echo "Tarpaulin not available (install: cargo install cargo-tarpaulin)"
elif [[ -f "go.mod" ]]; then
  echo "--- Go Coverage ---"
  go test -cover -coverprofile=coverage.out ./... 2>&1 && go tool cover -func=coverage.out 2>&1 || echo "Go coverage not available"
elif [[ -f "setup.py" ]] || [[ -f "pyproject.toml" ]] || [[ -f "requirements.txt" ]]; then
  echo "--- Python Coverage ---"
  # Prefer coverage.py if installed; else pytest-cov; else guide to install one
  if python -c "import coverage" 2>/dev/null; then
    python -m coverage run -m pytest 2>&1 && python -m coverage report --show-missing 2>&1
  elif python -c "import pytest_cov" 2>/dev/null; then
    python -m pytest --cov --cov-report=term-missing 2>&1
  else
    echo "No coverage tool installed. Install one of:"
    echo "  pip install pytest-cov    # then: pytest --cov"
    echo "  pip install coverage       # then: coverage run -m pytest && coverage report"
  fi
else
  echo "--- Unknown project type, no coverage analysis available ---"
fi
