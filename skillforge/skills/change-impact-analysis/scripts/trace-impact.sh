#!/bin/bash
# trace-impact.sh - Trace the blast radius of a changed symbol across the codebase
# Usage: bash ${CLAUDE_SKILL_DIR}/scripts/trace-impact.sh <symbol_name> [search_dir] [--depth N]
# Finds direct callers (layer 1) and, with --depth 2, transitive callers (layer 2 = callers of callers).
# Also reports definitions, test references, and config/doc usage.
set -uo pipefail

# --- arg parsing: pull out --depth N / --depth=N, keep positional args ---
DEPTH=1
POSITIONAL=()
while [[ $# -gt 0 ]]; do
  case "$1" in
    --depth=*) DEPTH="${1#*=}"; shift ;;
    --depth) DEPTH="${2:-1}"; shift 2 ;;
    *) POSITIONAL+=("$1"); shift ;;
  esac
done
SYMBOL="${POSITIONAL[0]:-}"
SEARCH_DIR="${POSITIONAL[1]:-.}"

if [[ -z "$SYMBOL" ]]; then
  echo "Usage: trace-impact.sh <symbol_name> [search_dir] [--depth N]"
  echo "Example: trace-impact.sh processRefund src/"
  echo "         trace-impact.sh usePlatformStore src/ --depth 2"
  exit 1
fi

# Escape for regex (basic)
SYM_ESC=$(printf '%s\n' "$SYMBOL" | sed 's/[][\\.^$*/]/\\&/g')

# Shared include list (code languages)
CODE_INCLUDES=(--include="*.java" --include="*.py" --include="*.js" --include="*.ts"
               --include="*.go" --include="*.rs" --include="*.kt" --include="*.cs"
               --include="*.vue" --include="*.jsx" --include="*.tsx"
               --include="*.swift" --include="*.m" --include="*.h")

run_grep() { grep "$@" 2>/dev/null || true; }

# Extract file path from grep -n output "path:lineno:content" where path may contain colons (Windows drive).
# Strip the last ":digits:rest" (lineno + content), leaving the path.
path_of() { sed -E 's/:[0-9]+:.*$//'; }

echo "=== Change Impact Trace: \"$SYMBOL\" in $SEARCH_DIR (depth=$DEPTH) ==="
echo ""

echo "--- Definitions / declarations (what you'd change) ---"
DEFOUT=$(run_grep -rnE "${SYM_ESC}" "$SEARCH_DIR" "${CODE_INCLUDES[@]}" \
  | grep -nE "(def |function |func |class |interface |const |let |var |public |private |protected |struct |record |enum ).*${SYM_ESC}" | head -20)
if [[ -n "$DEFOUT" ]]; then echo "$DEFOUT" | sed 's/^/DEF: /'; else echo "None found"; fi

echo ""
echo "--- Direct callers (blast radius layer 1) ---"
LAYER1=$(run_grep -rnE "${SYM_ESC}" "$SEARCH_DIR" "${CODE_INCLUDES[@]}" \
  | grep -vE "(def |function |func |class |interface |const |let |var |public |private |protected |struct |record |enum ).*${SYM_ESC}")
if [[ -n "$LAYER1" ]]; then
  echo "$LAYER1" | head -30 | sed 's/^/CALL: /'
  LAYER1_FILES=$(echo "$LAYER1" | path_of | sort -u)
else
  echo "None found"
  LAYER1_FILES=""
fi

# --- Layer 2: transitive callers (callers of the layer-1 files) ---
if [[ "$DEPTH" -ge 2 && -n "$LAYER1_FILES" ]]; then
  echo ""
  echo "--- Transitive callers (blast radius layer 2: callers of layer-1 files) ---"
  LAYER2_SEEN=""
  LAYER2_COUNT=0
  while IFS= read -r f; do
    [[ -z "$f" ]] && continue
    mod=$(basename "$f")
    mod="${mod%.*}"
    [[ "$mod" == "$SYMBOL" ]] && continue
    mod_esc=$(printf '%s\n' "$mod" | sed 's/[][\\.^$*/]/\\&/g')
    HITS=$(run_grep -rlnE "\b${mod_esc}\b" "$SEARCH_DIR" "${CODE_INCLUDES[@]}" \
      | grep -vFx "$f")
    if [[ -n "$HITS" ]]; then
      while IFS= read -r h; do
        if ! grep -qxF "$h" <<<"$LAYER2_SEEN"; then
          LAYER2_SEEN="${LAYER2_SEEN}${h}"$'\n'
          LAYER2_COUNT=$((LAYER2_COUNT + 1))
          echo "L2: $h  (via $mod <- $f)"
        fi
      done <<<"$HITS"
    fi
  done <<<"$LAYER1_FILES"
  if [[ "$LAYER2_COUNT" -eq 0 ]]; then
    echo "None found (no callers of the layer-1 files, or they're already in layer 1)"
  else
    echo "(end layer 2: $LAYER2_COUNT transitive caller files)"
  fi
fi

echo ""
echo "--- Test references (must-run set) ---"
TESTOUT=$(run_grep -rnE "${SYM_ESC}" "$SEARCH_DIR" "${CODE_INCLUDES[@]}" \
  | grep -iE "(test|spec|_test|Test\.|\.spec\.|/tests?/)" | head -30)
if [[ -n "$TESTOUT" ]]; then echo "$TESTOUT" | sed 's/^/TEST: /'; else echo "None found"; fi

echo ""
echo "--- Config / feature-flag references ---"
CFGOUT=$(run_grep -rnE "${SYM_ESC}" "$SEARCH_DIR" \
  --include="*.yaml" --include="*.yml" --include="*.json" --include="*.properties" \
  --include="*.toml" --include="*.env" --include="*.conf" | head -20)
if [[ -n "$CFGOUT" ]]; then echo "$CFGOUT" | sed 's/^/CFG: /'; else echo "None found"; fi

echo ""
echo "--- API / schema doc references ---"
DOCOUT=$(run_grep -rnE "${SYM_ESC}" "$SEARCH_DIR" --include="*.md" --include="*.adoc" | head -15)
if [[ -n "$DOCOUT" ]]; then echo "$DOCOUT" | sed 's/^/DOC: /'; else echo "None found"; fi

echo ""
echo "--- Count of references (total blast radius proxy) ---"
TOTAL=$(run_grep -rlE "${SYM_ESC}" "$SEARCH_DIR" "${CODE_INCLUDES[@]}" | wc -l | tr -d ' ')
echo "Files referencing symbol (layer 1): $TOTAL"
if [[ "$DEPTH" -ge 2 && -n "$LAYER2_SEEN" ]]; then
  echo "Transitive caller files (layer 2): $LAYER2_COUNT"
fi

echo ""
if [[ "$DEPTH" -ge 2 ]]; then
  echo "NOTE: Layer 2 derived from module basenames of layer-1 files; review for false positives."
else
  echo "NOTE: Pass --depth 2 to trace transitive callers (callers of callers)."
fi
