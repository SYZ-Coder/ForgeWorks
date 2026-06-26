#!/bin/bash
# scan-api-contract.sh - Lint an OpenAPI/contract for common gaps
# Usage: bash ${CLAUDE_SKILL_DIR}/scripts/scan-api-contract.sh <openapi.yaml|json> [docs_dir]
# Finds: duplicate operation IDs, non-versioned paths, operations, status codes,
#        sensitive (PII) fields, and TODO markers.
set -uo pipefail

CONTRACT="${1:-}"
DOCS_DIR="${2:-.}"

if [[ -z "$CONTRACT" ]]; then
  echo "Usage: scan-api-contract.sh <openapi.yaml|json> [docs_dir]"
  echo "Example: scan-api-contract.sh api/openapi.yaml"
  exit 1
fi

if [[ ! -f "$CONTRACT" ]]; then
  echo "Error: contract file not found: $CONTRACT"
  exit 1
fi

run_grep() { grep "$@" 2>/dev/null || true; }

echo "=== API Contract Scan: $CONTRACT ==="
echo ""

echo "--- Duplicate operation IDs (must be unique) ---"
# Extract just the operationId value (strip prefix + whitespace), then dedup
DUPS=$(run_grep -oE "operationId:[[:space:]]*[a-zA-Z0-9_]+" "$CONTRACT" \
  | sed -E 's/operationId:[[:space:]]*//' | sort | uniq -d)
if [[ -n "$DUPS" ]]; then
  echo "$DUPS" | sed 's/^/DUPLICATE: /'
else
  echo "None (all operation IDs unique)"
fi

echo ""
echo "--- Paths and version prefixes (flag un-versioned paths) ---"
UNVER=$(run_grep -nE "^\s+/[a-zA-Z]" "$CONTRACT" | grep -vE "/v[0-9]+/")
if [[ -n "$UNVER" ]]; then
  echo "WARNING: paths without /vN version prefix:"
  echo "$UNVER" | head -40 | sed 's/^/UNVERSIONED: /'
else
  run_grep -nE "^\s+/v[0-9]+/" "$CONTRACT" | head -40 | sed 's/^/PATH: /'
  echo "(all paths versioned)"
fi

echo ""
echo "--- Operations (review each for complete error responses) ---"
run_grep -nE "^\s+(get|post|put|patch|delete):" "$CONTRACT" | head -40 | sed 's/^/OP: /'
echo "(end)"

echo ""
echo "--- Status codes referenced (check 4xx/5xx present per op) ---"
run_grep -oE "'[0-9]{3}'|\"[0-9]{3}\"" "$CONTRACT" \
  | sort | uniq -c | sort -rn | head -20 | sed 's/^/CODE: /'
echo "(end)"

echo ""
echo "--- Potential sensitive (PII) fields in schema ---"
PII=$(run_grep -niE "(password|secret|token|ssn|credit_card|card_number|email|phone|mobile|id_card)" "$CONTRACT")
if [[ -n "$PII" ]]; then
  echo "$PII" | head -20 | sed 's/^/PII?: /'
else
  echo "None flagged"
fi

echo ""
echo "--- TODO / FIXME / TBD in contract ---"
TODO=$(run_grep -niE "\b(todo|fixme|tbd)\b|待定|待补|未定义" "$CONTRACT")
if [[ -n "$TODO" ]]; then
  echo "$TODO" | head -10 | sed 's/^/TODO: /'
else
  echo "None found"
fi

echo ""
echo "NOTE: Heuristic scan — review the responses block of each operation for completeness (every op should have 4xx/5xx)."
