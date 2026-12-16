---
parent-skill: error-handling
purpose: core
layer: 2
load-when: Agent needs the mental model and key abstractions
---
<!-- generated: do not edit — source: knowledge/atoms/php/error-handling/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Core guidance: PHP Error Handling

## Preserve the cause with the previous argument

When rethrowing, pass the caught exception as the third `$previous` constructor
argument (`throw new OrderException('...', 0, $e);`) rather than discarding it.

**Why:** Chaining keeps the original stack trace and message reachable via `getPrevious()`,
so the root cause is not lost when you present a domain-level type.

## Mark always-throwing functions with never

Give a function that always throws or exits the `never` return type
(`function fail(string $m): never`) so callers and analyzers know it does not return.

**Why:** `never` lets static analysis prune unreachable code after the call and treat the
helper as a terminating branch, tightening exhaustiveness checks.
