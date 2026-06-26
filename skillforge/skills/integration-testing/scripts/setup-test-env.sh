#!/bin/bash
# setup-test-env.sh - Detect and set up test environment (testcontainers/compose)
# Usage: bash ${CLAUDE_SKILL_DIR}/scripts/setup-test-env.sh [project_dir]
set -uo pipefail

TARGET_DIR="${1:-.}"
cd "$TARGET_DIR"

echo "=== Integration Test Environment Setup ==="

run_grep() { grep "$@" 2>/dev/null || true; }

if [[ -f "docker-compose.yml" ]] || [[ -f "docker-compose.yaml" ]]; then
  echo "--- Found docker-compose, starting services ---"
  docker compose up -d 2>&1 || docker-compose up -d 2>&1 || echo "  (compose start failed, may need manual run)"
  echo "  Services running:"
  docker compose ps 2>&1 || docker-compose ps 2>&1 || true
elif [[ -f "package.json" ]]; then
  echo "--- Node.js project ---"
  run_grep -q "testcontainers" package.json && echo "  testcontainers detected (auto-spins Docker services per test)"
  run_grep -q '"test:integration"' package.json && echo "  Run integration tests: npm run test:integration"
elif [[ -f "pom.xml" ]]; then
  echo "--- Maven project ---"
  run_grep -q "testcontainers" pom.xml && echo "  testcontainers detected"
  echo "  Run integration tests: mvn failsafe:integration-test"
elif [[ -f "build.gradle" ]] || [[ -f "build.gradle.kts" ]]; then
  echo "--- Gradle project ---"
  (run_grep -q "testcontainers" build.gradle build.gradle.kts 2>/dev/null) && echo "  testcontainers detected"
  echo "  Run integration tests: gradle integrationTest (or ./gradlew integrationTest)"
elif [[ -f "Cargo.toml" ]]; then
  echo "--- Rust project ---"
  echo "  Run integration tests: cargo test --test '*' (tests in tests/ dir)"
elif [[ -f "go.mod" ]]; then
  echo "--- Go project ---"
  echo "  Integration tests: files named *_test.go with //go:build integration"
  echo "  Run: go test -tags=integration ./..."
elif [[ -f "setup.py" ]] || [[ -f "pyproject.toml" ]] || [[ -f "requirements.txt" ]]; then
  echo "--- Python project ---"
  for depfile in pyproject.toml requirements.txt setup.py; do
    [[ -f "$depfile" ]] || continue
    if run_grep -qiE "testcontainers|docker-compose" "$depfile"; then
      echo "  testcontainers/docker-compose detected in $depfile"
    fi
  done
  echo "  Run integration tests: pytest tests/ -m integration   (mark with @pytest.mark.integration)"
  echo "  Or with a live DB: docker run -d -p 5432:5432 postgres:15"
else
  echo "--- Unknown project type — no integration-test setup detected ---"
fi

echo ""
echo "--- Docker availability ---"
if docker info >/dev/null 2>&1; then
  echo "  Docker: available (testcontainers/compose will work)"
else
  echo "  Docker: NOT available (install Docker Desktop, or tests will skip containerized deps)"
fi
