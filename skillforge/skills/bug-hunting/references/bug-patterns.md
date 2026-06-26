# Bug Pattern Catalog

A structured catalog of common bug patterns for systematic hunting.

## 1. Null / Undefined / None Errors
- **Null pointer dereference**: accessing properties/methods on null object
- **Undefined variable**: using variable before initialization
- **None return mishandling**: not checking for None/null returns
- **Optional chaining overuse**: `?.` silently skipping operations that should fail
- **Type confusion**: assuming a value is non-null without verification

## 2. Race Conditions & Concurrency
- **Shared state mutation**: multiple threads/processes modifying same data
- **Check-then-act**: condition checked then action taken without atomicity (TOCTOU)
- **Deadlock**: circular dependency in lock acquisition
- **Stale read**: reading data modified by concurrent writer
- **Lost update**: concurrent writes overwriting each other

## 3. Memory & Resource Issues
- **Memory leak**: objects kept alive by unintended references
- **Resource exhaustion**: not releasing file handles/connections/buffers
- **Unbounded growth**: collections growing without limit checks
- **Double free / double release**: releasing same resource twice
- **Use after free**: accessing resource after release

## 4. Logic Errors
- **Wrong comparison**: `=` vs `==`, identity vs equality
- **Off-by-one**: loop bounds, array indexing, pagination offsets
- **Boolean inversion**: `&&`/`||` confusion, negation of complex conditions
- **Missing break**: switch/case fallthrough where not intended
- **Wrong operator precedence**: arithmetic or logical operator ordering
- **Integer division**: unexpected truncation in typed languages

## 5. Error Handling Failures
- **Empty catch block**: catching exceptions but doing nothing (CRITICAL)
- **Catch too broad**: catching `Exception`/`Error` instead of specific types
- **Swallowed error**: logging but not propagating or surfacing to user
- **Unjustified fallback**: defaulting to alternative without user awareness
- **Mock in production**: falling back to mock/fake outside test code

## 6. Input Validation
- **Missing validation**: no bounds/type/format checks on inputs
- **Injection**: SQL, command, XSS, LDAP from unsanitized user input
- **Type confusion**: assuming input type without verification
- **Encoding issues**: Unicode, special chars, locale-dependent parsing
- **Path traversal**: `../` sequences accessing unintended files

## 7. State Management
- **State drift**: state diverges from expected due to partial updates
- **Orphan state**: state left after component/module removal
- **Stale state**: using cached state that no longer reflects reality
- **Partial state**: incomplete state from interrupted operations
- **Circular dependency**: state referencing itself, causing infinite loops

## 8. API & Integration
- **Unexpected response**: not handling error status codes or error bodies
- **Timeout not handled**: assuming remote calls always complete quickly
- **Retry without limit**: infinite retry loops on transient failures
- **Assumption about order**: expecting API calls to return in specific order
- **Missing idempotency**: retried requests causing duplicate side effects

## 9. Floating Point & Numeric
- **Equality comparison**: `==` on floats (use epsilon)
- **Accumulated error**: summing many small floats
- **NaN propagation**: NaN poisoning calculations
- **Overflow/underflow**: exceeding numeric type bounds
- **Currency as float**: use decimal/integer for money

## 10. Resource/Scope Leaks
- **Unclosed resource**: file/socket/connection not in try/finally
- **Event listener leak**: adding listeners without removing
- **Timer leak**: setInterval/setTimeout without clearing
- **Subscription leak**: not unsubscribing after use
