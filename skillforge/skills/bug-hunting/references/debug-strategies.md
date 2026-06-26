# Debugging Strategies by Language

## JavaScript / TypeScript
- **Error tracing**: follow stack traces, check async promise chains (unhandled rejections)
- **Node.js**: `node --inspect`, `console.trace()`, `debugger` statement, Chrome DevTools
- **React**: check component lifecycle, state updates (stale closures), prop drilling, effect deps
- **Common pitfalls**: `==` vs `===`, async/await without try/catch, event listener leaks
- **Tools**: ESLint, TypeScript compiler, Chrome DevTools, `ndb`

## Python
- **Error tracing**: follow exception chains, `traceback.format_exc()`, `logging.exception()`
- **Debugging tools**: `pdb`, `ipdb`, `breakpoint()`, `python -m pdb script.py`
- **Common pitfalls**: mutable default args (`def f(x=[])`), `is` vs `==`, None comparisons
- **Django**: check middleware order, signal handlers, queryset lazy evaluation
- **Asyncio**: unhandled exceptions in tasks, `gather` vs `wait`, cancellation

## Java / Kotlin
- **Error tracing**: follow exception stack traces, check suppressed exceptions, `Throwable.getCause()`
- **Debugging tools**: IDE debugger, `jstack` (threads), `jmap` (memory), `jconsole`
- **Common pitfalls**: NullPointerException, ConcurrentModificationException, class loading
- **Spring**: bean lifecycle, proxy issues (self-invocation), transaction boundaries, `@Transactional` pitfalls
- **Concurrency**: `synchronized` vs `ReentrantLock`, `volatile` visibility, `Atomic*` classes

## Rust
- **Error tracing**: follow `Result`/`Option` chains, `?` operator propagation
- **Debugging tools**: `rust-gdb`, `rust-lldb`, `println!` debugging, `dbg!()` macro
- **Common pitfalls**: `unwrap()` on `None`, lifetime/borrow checker violations, integer overflow
- **Async**: `tokio` task panics, blocking in async context, `Send` bounds

## Go
- **Error tracing**: follow error propagation chain (no exceptions), check `err != nil`
- **Debugging tools**: `delve` (`dlv`), `pprof` for performance, `go tool trace`
- **Common pitfalls**: nil interface vs nil pointer, goroutine leaks, channel deadlocks
- **Concurrency**: run with `-race` flag to detect race conditions; unbuffered vs buffered channels
- **Error wrapping**: `fmt.Errorf("...: %w", err)` for context, `errors.Is`/`errors.As`

## C / C++
- **Error tracing**: segmentation fault → check via GDB backtrace
- **Debugging tools**: GDB (`gdb -ex run -ex bt`), Valgrind (memory), AddressSanitizer (`-fsanitize=address`), UBSan
- **Common pitfalls**: buffer overflow, use-after-free, double-free, uninitialized memory, off-by-one
- **Memory**: use smart pointers (`unique_ptr`/`shared_ptr`), RAII pattern, avoid manual `malloc`/`free`
- **Threading**: data races (use ThreadSanitizer), deadlocks (lock ordering)
