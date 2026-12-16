---
parent-skill: error-handling
purpose: pitfalls
layer: 2
load-when: Agent hits a subtle bug or unexpected behavior
---
<!-- generated: do not edit — source: knowledge/atoms/php/error-handling/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Pitfalls: PHP Error Handling

## catch(Exception) misses Error types

`catch (\Exception $e)` does not catch `\Error` subtypes (`TypeError`,
`UnhandledMatchError`), because both extend `\Throwable`, not `\Exception`.

**Why:** Code expecting to catch "everything" with `\Exception` lets engine errors slip through uncaught.

**Fix:** Catch `\Throwable` at a top-level boundary when you genuinely must handle both
exceptions and errors; otherwise catch the specific exception types you can recover from.

## Rethrowing without the previous exception

Catching a low-level error and throwing a new one without passing `$previous` drops
the original stack trace and root cause.

**Why:** The rethrown exception points only at the rethrow site, so the actual failure location is lost in logs.

**Fix:** Always pass the caught exception as the third constructor argument
(`throw new DomainException('...', 0, $e);`) so `getPrevious()` retains the cause.

## Empty catch block silently swallows failures

A `catch (\Throwable $e) {}` with an empty body discards the error and lets execution continue as if nothing failed.

**Why:** The program proceeds in an invalid state and the failure disappears, making the bug nearly impossible to trace.

**Fix:** Handle, log, or rethrow the exception; if catching truly is intentional (e.g. optional
cache warm-up), log at minimum and document why it is safe to ignore.
