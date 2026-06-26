#!/bin/bash
# trace-error.sh - Automated error tracing helper
# Usage: bash ${CLAUDE_SKILL_DIR}/scripts/trace-error.sh <error_message> <search_directory>
set -uo pipefail

ERROR_MSG="${1:-}"
SEARCH_DIR="${2:-.}"

if [[ -z "$ERROR_MSG" ]]; then
  echo "Usage: trace-error.sh <error_message> <search_directory>"
  echo "Example: trace-error.sh 'NullPointerException' src/"
  exit 1
fi

run_grep() { grep "$@" 2>/dev/null || true; }

echo "=== Error Tracing: \"$ERROR_MSG\" ==="
echo ""

echo "--- Files containing error message ---"
HITS=$(run_grep -rln "$ERROR_MSG" "$SEARCH_DIR" \
  --include="*.java" --include="*.py" --include="*.js" --include="*.ts" \
  --include="*.go" --include="*.rs" --include="*.c" --include="*.cpp" \
  --include="*.vue" --include="*.jsx" --include="*.tsx" --include="*.kt")
if [[ -n "$HITS" ]]; then echo "$HITS"; else echo "No direct matches found"; fi

echo ""
echo "--- Exception/error throw sites ---"
run_grep -rnE "throw\b|raise\b|panic\(|Error\(|Exception\(" "$SEARCH_DIR" \
  --include="*.java" --include="*.py" --include="*.js" --include="*.ts" \
  --include="*.go" --include="*.rs" --include="*.vue" --include="*.jsx" --include="*.tsx" \
  --include="*.kt" --include="*.swift" --include="*.m" --include="*.h" \
  -l | head -20
echo "(end)"

echo ""
echo "--- Error handling patterns (catch/except/try) ---"
run_grep -rnE "catch\b|except\b|try\s*\{|recover\(\)|\.catch\(|onError" "$SEARCH_DIR" \
  --include="*.java" --include="*.py" --include="*.js" --include="*.ts" \
  --include="*.go" --include="*.rs" --include="*.vue" --include="*.jsx" --include="*.tsx" \
  --include="*.kt" --include="*.swift" --include="*.m" --include="*.h" \
  -l | head -20
echo "(end)"

echo ""
echo "--- Recent git changes (possible cause) ---"
git log --oneline -10 2>/dev/null || echo "Not a git repository"
