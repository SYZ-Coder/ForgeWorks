#!/bin/bash
# extract-acceptance-criteria.sh - Scan requirement text for acceptance-criteria-shaped sentences
# Usage: bash ${CLAUDE_SKILL_DIR}/scripts/extract-acceptance-criteria.sh <requirement_file_or_dir>
# Finds Given/When/Then-shaped sentences, normative statements, and ambiguity markers.
# Supports both English and Chinese requirement text.
set -uo pipefail

TARGET="${1:-}"
if [[ -z "$TARGET" ]]; then
  echo "Usage: extract-acceptance-criteria.sh <requirement_file_or_dir>"
  echo "Example: extract-acceptance-criteria.sh requirements/"
  exit 1
fi

if [[ ! -e "$TARGET" ]]; then
  echo "Error: target not found: $TARGET"
  exit 1
fi

# grep wrapper that tolerates no-match (exit 1) without tripping set -e
run_grep() {
  # $@ = grep args
  grep "$@" 2>/dev/null || true
}

echo "=== Acceptance-Criteria Extraction from: $TARGET ==="
echo ""

echo "--- Given/When/Then-shaped sentences (EN + CN 前提/当/那么) ---"
run_grep -rniE "\b(given|when|then)\b|前提|假设|当.{0,8}(时|后)|那么|则" "$TARGET" \
  --include="*.md" --include="*.txt" --include="*.feature" | head -40
echo "(end)"

echo ""
echo "--- Normative statements (EN should/must/shall + CN 必须/应/不得) ---"
run_grep -rniE "\b(should|must|shall)\b|必须|应当?|不得|禁止|需要|要求" "$TARGET" \
  --include="*.md" --include="*.txt" | head -40
echo "(end)"

echo ""
echo "--- Ambiguity markers (vague words needing clarification, EN + CN) ---"
run_grep -rniE "\b(appropriate|correctly|properly|reasonable|normal|fast|efficient|user-friendly|as needed|etc\.?)\b|正确|合理|适当|正常|快速|高效|友好|尽快|相关|等等" "$TARGET" \
  --include="*.md" --include="*.txt" | head -30
echo "(end)"

echo ""
echo "--- TODO / TBD / unclear markers (EN + CN 待定/未定) ---"
run_grep -rniE "\b(todo|tbd|tbc|unclear|to be defined|to be determined)\b|待定|未定|待确认|未确认|暂定|不清楚|后续确定" "$TARGET" \
  --include="*.md" --include="*.txt" | head -20
echo "(end)"
