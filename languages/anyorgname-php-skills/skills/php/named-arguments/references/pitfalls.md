---
parent-skill: named-arguments
purpose: pitfalls
layer: 2
load-when: Agent hits a subtle bug or unexpected behavior
---
<!-- generated: do not edit — source: knowledge/atoms/php/named-arguments/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Pitfalls: PHP Named Arguments

## Renaming a parameter breaks named callers

Once callers use named arguments, the parameter name becomes part of the public API;
renaming it breaks every named call site.

**Why:** A rename that was a safe internal change now throws `unknown named parameter` at callers.

**Fix:** Treat parameter names of public/library APIs as stable, and when you must rename,
ship it as a documented breaking change with a deprecation window.

## A positional argument after a named one is fatal

Placing a positional argument after a named argument (`f(name: $a, $b)`) is a fatal
`cannot use positional argument after named argument` error.

**Why:** The mistake fails hard rather than silently, but surprises developers mixing the two styles.

**Fix:** List all positional arguments first, then the named ones; or name every argument.

## Named args into variadics become string keys

Passing named arguments into a variadic parameter (`...$args`) collects them as
string-keyed entries in `$args`, not positional ones.

**Why:** Code that indexes the variadic array numerically (`$args[0]`) silently misses the named entries.

**Fix:** Read variadic values by their string key, or avoid mixing named arguments with a
numerically-indexed variadic.
