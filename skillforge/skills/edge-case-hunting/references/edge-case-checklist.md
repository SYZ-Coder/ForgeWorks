# Edge Case Checklist

A structured checklist to hunt edge cases systematically. Run through each category.

## Numeric Edge Cases
- [ ] 0, 1, -1
- [ ] `INT_MAX`, `INT_MIN`, `UINT_MAX`
- [ ] Negative where positive expected
- [ ] Floating point: NaN, Infinity, -Infinity, -0.0
- [ ] Very small floats (denormals), precision loss
- [ ] Currency: avoid float, use decimal/integer cents
- [ ] Division by zero, modulo by zero
- [ ] Integer overflow on multiplication/addition

## String / Collection Edge Cases
- [ ] Empty string `""`, empty collection `[]`
- [ ] Single element
- [ ] Null vs empty (they differ!)
- [ ] Whitespace-only, leading/trailing whitespace
- [ ] Unicode: combining chars, surrogate pairs, RTL, emoji, zero-width
- [ ] Very long string (DoS via length)
- [ ] Duplicate elements
- [ ] Sorted vs reverse-sorted vs shuffled

## Date / Time Edge Cases
- [ ] Leap year (Feb 29)
- [ ] Daylight saving transitions (ambiguous/missing times)
- [ ] Timezone conversions, UTC vs local
- [ ] Date before epoch / far future
- [ ] Millisecond precision, rounding
- [ ] Duration crossing midnight

## Null / Optional Edge Cases
- [ ] Null where object expected
- [ ] Optional/None return not checked
- [ ] Null in nested structures (`a.b.c` where `b` is null)
- [ ] Empty optional vs null optional

## Concurrency Edge Cases
- [ ] Two writers to same resource
- [ ] Read during write (torn read)
- [ ] Operation invoked twice (idempotency)
- [ ] Cancellation mid-operation (cleanup)
- [ ] Deadlock (lock ordering)
- [ ] Timeout during distributed commit

## File / IO Edge Cases
- [ ] File not found, permission denied
- [ ] File is directory, directory is file
- [ ] Disk full, read-only filesystem
- [ ] Path traversal (`../`)
- [ ] Symlink loops
- [ ] Concurrent file access

## Network / API Edge Cases
- [ ] Timeout, connection refused, DNS failure
- [ ] Malformed response, unexpected status code
- [ ] Partial response (connection dropped mid-stream)
- [ ] Duplicate request (idempotency)
- [ ] Out-of-order responses
- [ ] Rate limit (429), server error (500/502/503)

## State Edge Cases
- [ ] Initial state (nothing initialized yet)
- [ ] Final state (resource cleaned up)
- [ ] Re-entrant: operation called during itself
- [ ] State after error recovery
- [ ] State after rollback

## Security Edge Cases
- [ ] Injection: SQL, command, LDAP, NoSQL, log
- [ ] XSS: reflected, stored, DOM
- [ ] Path traversal, SSRF
- [ ] Auth bypass, privilege escalation
- [ ] Algorithmic complexity attacks (pathological input → O(n²))
- [ ] Resource exhaustion (zip bomb, billion laughs)
