#!/bin/bash
# generate-changelog.sh - Generate a changelog from conventional commits between two refs
# Usage: bash ${CLAUDE_SKILL_DIR}/scripts/generate-changelog.sh [from_ref] [to_ref]
# Defaults: from_ref = previous tag, to_ref = HEAD
set -euo pipefail

FROM="${1:-}"
TO="${2:-HEAD}"

# If no FROM given, try the previous tag
if [[ -z "$FROM" ]]; then
  PREV_TAG=$(git describe --tags --abbrev=0 2>/dev/null || true)
  FROM="${PREV_TAG:-HEAD~50}"
fi

echo "=== Changelog: $FROM..$TO ==="
echo ""

if ! git rev-parse --is-inside-work-tree >/dev/null 2>&1; then
  echo "Not a git repository — cannot generate changelog."
  exit 1
fi

echo "## Changelog"
echo ""

print_section() {
  local label="$1" prefix="$2"
  local entries
  entries=$(git log --format="%s" "$FROM..$TO" 2>/dev/null | grep -E "^${prefix}" | sed -E "s/^${prefix}[a-z]*\(?[a-z]*\)?:\s*//" || true)
  if [[ -n "$entries" ]]; then
    echo "### $label"
    echo "$entries" | sed 's/^/- /'
    echo ""
  fi
}

print_section "Added" "feat"
print_section "Fixed" "fix"
print_section "Changed" "refactor"
print_section "Performance" "perf"
print_section "Documentation" "docs"
print_section "Other" "chore"
print_section "Build" "build"

# Breaking changes
BREAKING=$(git log --format="%s" "$FROM..$TO" 2>/dev/null | grep -iE "BREAKING CHANGE|!:" || true)
if [[ -n "$BREAKING" ]]; then
  echo "### ⚠️ Breaking"
  echo "$BREAKING" | sed 's/^/- /'
  echo ""
fi

COMMIT_COUNT=$(git rev-list --count "$FROM..$TO" 2>/dev/null || echo "?")
echo "---"
echo "_$COMMIT_COUNT commits from $FROM to $TO_"
