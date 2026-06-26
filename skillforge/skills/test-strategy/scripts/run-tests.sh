#!/bin/bash
# run-tests.sh - Detect project type and run appropriate test command
# Usage: bash ${CLAUDE_SKILL_DIR}/scripts/run-tests.sh [target_directory]
set -uo pipefail

TARGET_DIR="${1:-.}"
cd "$TARGET_DIR"

if [[ -f "package.json" ]]; then
  echo "=== Node.js project detected ==="
  if grep -q '"jest"' package.json 2>/dev/null; then
    npx jest --coverage 2>&1 || npx jest 2>&1 || npm test 2>&1
  else
    npm test 2>&1
  fi
elif [[ -f "pom.xml" ]]; then
  echo "=== Maven project detected ==="
  mvn test 2>&1
elif [[ -f "build.gradle" ]] || [[ -f "build.gradle.kts" ]]; then
  echo "=== Gradle project detected ==="
  (gradle test 2>&1 || ./gradlew test 2>&1)
elif [[ -f "Package.swift" ]]; then
  echo "=== Swift Package project detected ==="
  swift test 2>&1
elif find . -maxdepth 2 \( -name "*.xcodeproj" -o -name "*.xcworkspace" \) 2>/dev/null | grep -q .; then
  echo "=== Xcode (iOS/macOS) project detected ==="
  echo "Run manually: xcodebuild test -scheme <Scheme> -destination 'platform=iOS Simulator,name=iPhone 15'"
elif [[ -f "Cargo.toml" ]]; then
  echo "=== Rust project detected ==="
  cargo test 2>&1
elif [[ -f "go.mod" ]]; then
  echo "=== Go project detected ==="
  go test -cover ./... 2>&1
elif [[ -f "setup.py" ]] || [[ -f "pyproject.toml" ]] || [[ -f "requirements.txt" ]]; then
  echo "=== Python project detected ==="
  # Only use --cov if pytest-cov is actually installed (else pytest errors on the flag)
  if python -c "import pytest_cov" 2>/dev/null; then
    python -m pytest --cov 2>&1
  else
    echo "(pytest-cov not installed — running tests without coverage. Install: pip install pytest-cov)"
    python -m pytest 2>&1 || pytest 2>&1
  fi
elif [[ -f "Makefile" ]]; then
  echo "=== Make-based project detected ==="
  make test 2>&1
else
  echo "=== Unknown project type ==="
  echo "No recognized project configuration found in $TARGET_DIR"
  echo "(Supported: node, maven, gradle, xcode, swift, cargo, go, python, make)"
  exit 1
fi
