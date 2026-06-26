---
name: Security Patterns
description: This skill should be used when the user asks to "check for security issues", "audit security", "find vulnerabilities", "is this code secure", "injection risk", "XSS", "SQL injection", "command injection", "dangerous code", or mentions security review, vulnerability scanning, OWASP, or secure coding.
version: 0.1.0
---

# Security Patterns Skill

Pattern-based and vulnerability-class-based security review. Zero tolerance for silent failures and injection risks.

## Nine Pattern Checks (regex/substring on edits)

These run as fast pre-filters on code changes:

1. **Command injection**: `os.system`, `subprocess` with shell=True, `exec()` with user input
2. **XSS**: `innerHTML`, `dangerouslySetInnerHTML`, unescaped template literals in HTML
3. **eval usage**: `eval(`, `Function(`, `new Function` with dynamic content
4. **Dangerous HTML**: unescaped user input rendered to DOM
5. **Pickle deserialization**: `pickle.loads`, `yaml.load` (unsafe), untrusted data
6. **os.system calls**: shell execution with string concatenation
7. **SQL injection**: string-concatenated queries, `execute("..." + user_input)`
8. **Hardcoded secrets**: API keys, passwords, tokens in source
9. **Path traversal**: `../` in file paths, user-controlled path joins

## Vulnerability Classes (25+)

### Injection
- **SQL injection**: use parameterized queries, never string concat
- **Command injection**: use argument arrays, never shell=True with user input
- **LDAP/NoSQL injection**: validate and parameterize
- **Log injection**: sanitize newlines in log input
- **Template injection**: avoid eval in template engines

### Cross-Site
- **XSS**: escape output, use textContent not innerHTML, CSP headers
- **CSRF**: anti-CSRF tokens, SameSite cookies
- **SSRF**: validate/whitelist outbound URLs, block internal IPs
- **Open redirect**: validate redirect targets

### Auth & Access
- **Broken auth**: strong password hashing (bcrypt/argon2), session invalidation
- **Privilege escalation**: check authz on every privileged operation
- **Missing access control**: verify object ownership, IDOR prevention
- **JWT issues**: verify signature, check expiry, don't store secrets in payload

### Data
- **Sensitive data exposure**: encrypt at rest/in transit, no secrets in logs
- **Insecure deserialization**: don't pickle/yaml.load untrusted data
- **Path traversal**: canonicalize paths, reject `../`, use allowlists
- **XXE**: disable external entity processing in XML parsers

### Crypto
- **Weak crypto**: use AES-GCM/ChaCha20, never MD5/SHA1 for passwords
- **Hardcoded keys**: use key management (KMS), not source code
- **Weak randomness**: use `secrets`/`crypto.random`, not `random` for security

### Resource & DoS
- **ReDoS**: catastrophic backtracking regex, test with evil inputs
- **Zip bomb / billion laughs**: limit decompressed size/depth
- **Algorithmic complexity attacks**: pathological input → O(n²)
- **Resource exhaustion**: rate limiting, connection limits

### Config
- **Default credentials**: change defaults, fail closed
- **Verbose errors**: don't leak stack traces/secrets to users
- **Missing security headers**: HSTS, X-Content-Type-Options, CSP
- **Insecure dependencies**: pin and audit (npm audit, pip-audit)

## Dangerous Commands to Block

These should never run unguarded:
- `rm -rf /`, `rm -rf $HOME`, `rm -rf ~`, `rm -rf C:\Windows`
- `mkfs.*` (format filesystem)
- `dd if=* of=/dev/sd*` (raw disk write)
- `:(){ :|:& };:` (fork bomb)
- `chmod -R 777 /`
- `curl/wget | sh` (remote script execution)

## Review Process

For security review of code changes:
1. **Identify all input boundaries**: where does untrusted data enter?
2. **Trace data flow**: does user input reach a sink (query/exec/render/file)?
3. **Check sanitization**: is input validated/escaped before the sink?
4. **Verify authz**: does every privileged path check permissions?
5. **Scan for dangerous patterns** (the 9 checks above)
6. **Assess severity**: Critical (RCE/data breach) / High (privilege escalation) / Medium (info leak) / Low (hardening)

## Output Format

For each finding:
- **Severity**: Critical / High / Medium / Low
- **Location**: `file:line`
- **Vulnerability class**: (e.g., "SQL Injection")
- **Issue**: what's wrong, with concrete attack vector
- **Impact**: what an attacker could do
- **Fix**: specific secure code change

For the full pattern regex library and OWASP mapping, consult **`references/vulnerability-classes.md`**.
For automated pattern scanning, use **`scripts/scan-patterns.sh`**.
