#!/bin/bash
# scan-patterns.sh - Scan code for security patterns
# Usage: bash ${CLAUDE_SKILL_DIR}/scripts/scan-patterns.sh <search_directory>
# Covers backend (py/js/ts/java/go) + frontend (vue/jsx/tsx) + mobile (kt/swift/m).
set -uo pipefail

SEARCH_DIR="${1:-.}"

run_grep() { grep "$@" 2>/dev/null || true; }

# Mobile language includes
MOB="--include=*.kt --include=*.swift --include=*.m --include=*.h"

echo "=== Security Pattern Scan: $SEARCH_DIR ==="
echo ""

echo "--- [1] Command Injection ---"
H=$(run_grep -rnE "os\.system\(|subprocess\.[a-z]+\([^)]*shell=True|os\.popen\(|child_process\.exec\(|Runtime\.getRuntime\(\)\.exec\(|ProcessBuilder\(" "$SEARCH_DIR" \
  --include="*.py" --include="*.js" --include="*.ts" --include="*.java" --include="*.go" --include="*.vue" $MOB | head -20)
[[ -n "$H" ]] && echo "$H" || echo "  clean"

echo ""
echo "--- [2] XSS / unsafe HTML render (innerHTML, v-html, loadHTMLString) ---"
H=$(run_grep -rnE "innerHTML\s*=|dangerouslySetInnerHTML|v-html|loadHTMLString|evaluateJavaScript" "$SEARCH_DIR" \
  --include="*.js" --include="*.jsx" --include="*.ts" --include="*.tsx" --include="*.vue" $MOB | head -20)
[[ -n "$H" ]] && echo "$H" || echo "  clean"

echo ""
echo "--- [3] eval / Function() ---"
H=$(run_grep -rnE "\beval\s*\(|new Function\(" "$SEARCH_DIR" \
  --include="*.js" --include="*.ts" --include="*.vue" --include="*.jsx" --include="*.tsx" --include="*.py" | head -20)
[[ -n "$H" ]] && echo "$H" || echo "  clean"

echo ""
echo "--- [4] SQL Injection (string concat in queries) ---"
H=$(run_grep -rnE "execute\([^)]*\+|query\([^)]*\+|cursor\.execute\([^)]*f\"|\.raw\([^)]*\+|rawQuery\([^)]*\+" "$SEARCH_DIR" \
  --include="*.py" --include="*.js" --include="*.ts" --include="*.java" --include="*.go" $MOB | head -20)
[[ -n "$H" ]] && echo "$H" || echo "  clean"

echo ""
echo "--- [5] Insecure Deserialization (pickle/yaml.load/NSKeyedUnarchiver) ---"
H=$(run_grep -rnE "pickle\.loads?\(|yaml\.load\(|NSKeyedUnarchiver\.unarchive|ObjectInputStream" "$SEARCH_DIR" \
  --include="*.py" --include="*.java" --include="*.kt" --include="*.swift" --include="*.m" | head -20)
[[ -n "$H" ]] && echo "$H" || echo "  clean"

echo ""
echo "--- [6] Hardcoded Secrets ---"
H=$(run_grep -rnE "(api_?key|password|secret|token|aws_secret)\s*=\s*[\"'][A-Za-z0-9+/=_-]{16,}" "$SEARCH_DIR" \
  --include="*.py" --include="*.js" --include="*.ts" --include="*.java" --include="*.go" --include="*.vue" $MOB | head -20)
[[ -n "$H" ]] && echo "$H" || echo "  clean"

echo ""
echo "--- [7] Path Traversal (user input joined into file paths) ---"
H=$(run_grep -rnE "(path|fs|os)\.join\([^)]*(req|input|param|user|filename|name)|new File\([^)]*(req|input|param|user)|open\([^)]*(req|input|param|user)" "$SEARCH_DIR" \
  --include="*.py" --include="*.js" --include="*.ts" --include="*.java" --include="*.go" --include="*.vue" $MOB | head -20)
[[ -n "$H" ]] && echo "$H" || echo "  clean"

echo ""
echo "--- [8] Weak Crypto (MD5/SHA1 for passwords) ---"
H=$(run_grep -rnE "hashlib\.md5\(|hashlib\.sha1\(|createHash\(['\"](md5|sha1)|MessageDigest\.getInstance\(['\"](MD5|SHA-?1)" "$SEARCH_DIR" \
  --include="*.py" --include="*.js" --include="*.ts" --include="*.java" --include="*.go" --include="*.kt" --include="*.swift" | head -20)
[[ -n "$H" ]] && echo "$H" || echo "  clean"

echo ""
echo "--- [9] Disabled TLS verification ---"
H=$(run_grep -rnE "verify\s*=\s*False|rejectUnauthorized\s*:\s*false|SSL_VERIFY|InsecureSkipVerify|allowsAnyHTTPSCertificate|setHostnameVerifier\(ALLOW_ALL" "$SEARCH_DIR" \
  --include="*.py" --include="*.js" --include="*.ts" --include="*.go" --include="*.java" --include="*.kt" --include="*.swift" --include="*.m" | head -20)
[[ -n "$H" ]] && echo "$H" || echo "  clean"

echo ""
echo "--- [10] Mobile: insecure local storage (secrets in SharedPreferences/NSUserDefaults/Keychain plaintext) ---"
H=$(run_grep -rnE "getSharedPreferences|SharedPreferences\.|NSUserDefaults|\.setObject\(.*[\"'](password|token|secret|key)" "$SEARCH_DIR" \
  --include="*.kt" --include="*.java" --include="*.swift" --include="*.m" | head -20)
[[ -n "$H" ]] && echo "$H" || echo "  clean"

echo ""
echo "--- [11] Mobile: hardcoded keys in resources (strings.xml / Info.plist) ---"
H=$(run_grep -rniE "<string [^>]*(password|secret|api_key|token)[^>]*>[^<]+</string>|<key>(password|secret|token)" "$SEARCH_DIR" \
  --include="*.xml" --include="*.plist" | head -20)
[[ -n "$H" ]] && echo "$H" || echo "  clean"

echo ""
echo "=== Scan complete ==="
