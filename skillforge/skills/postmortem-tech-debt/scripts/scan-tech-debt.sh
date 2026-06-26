#!/bin/bash
# scan-tech-debt.sh - Scan codebase for tech-debt markers (TODO/FIXME/HACK/XXX/WORKAROUND/DEPRECATED)
# Usage: bash ${CLAUDE_SKILL_DIR}/scripts/scan-tech-debt.sh [search_dir]
# Outputs a debt registry draft grouped by marker and file, with counts.
# Robust to spaces and colons in file paths (e.g. Windows drive letters).
set -uo pipefail

SEARCH_DIR="${1:-.}"

# Marker patterns (case-insensitive, word-boundary)
MARKERS='TODO|FIXME|HACK|XXX|WORKAROUND|DEPRECATED'

echo "=== Tech Debt Scan: $SEARCH_DIR ==="
echo ""

# grep output format: PATH:LINENO:MARKER  (PATH may contain colons/spaces; LINENO+MARKER are the last two fields)
INCLUDES=(--include="*.java" --include="*.py" --include="*.js" --include="*.ts"
          --include="*.go" --include="*.rs" --include="*.kt" --include="*.cs"
          --include="*.jsx" --include="*.tsx" --include="*.vue"
          --include="*.swift" --include="*.m" --include="*.h")

echo "--- Per-marker counts ---"
HITS=$(grep -rnoiE "$MARKERS" "$SEARCH_DIR" "${INCLUDES[@]}" 2>/dev/null || true)
if [[ -n "$HITS" ]]; then
  echo "$HITS" | sed -E 's/.*://' | sort | uniq -c | sort -rn | awk '{printf "  %s\t%d\n", $2, $1}'
else
  echo "  none found"
fi
echo ""

echo "--- Top files by debt-marker count ---"
FILES=$(grep -rloiE "$MARKERS" "$SEARCH_DIR" "${INCLUDES[@]}" 2>/dev/null || true)
if [[ -n "$FILES" ]]; then
  echo "$FILES" | sort | uniq -c | sort -rn | head -15 \
    | awk '{n=$1; sub(/^ *[0-9]+ /,""); printf "  %d\t%s\n", n, $0}'
else
  echo "  none found"
fi
echo ""

echo "--- Debt entries (draft registry) ---"
echo "ID | Location | Marker | Line | Severity=? | Status=open"
if [[ -n "$HITS" ]]; then
  echo "$HITS" | head -50 \
    | sed -E 's/(.*):([0-9]+):([A-Za-z]+)$/\3|\1|\2/' \
    | awk -F'|' '{printf "TD-%03d | %s | %s | %s | ? | open\n", NR, $2, toupper($1), $3}'
else
  echo "  none found"
fi
echo ""
echo "NOTE: Severity, interest, and trigger-to-pay need manual assessment (see references/postmortem-templates.md)."
