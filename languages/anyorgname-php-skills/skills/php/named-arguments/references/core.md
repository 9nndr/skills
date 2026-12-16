---
parent-skill: named-arguments
purpose: core
layer: 2
load-when: Agent needs the mental model and key abstractions
---
<!-- generated: do not edit — source: knowledge/atoms/php/named-arguments/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Core guidance: PHP Named Arguments

## Named arguments free you from parameter order

Once every argument is named, pass them in any order that reads best; the runtime
binds by name, not position.

**Why:** Order independence lets the call site group related arguments logically and stops a
reordered signature from silently swapping same-typed values.

## Pair named arguments with promoted constructors

When constructing value objects with promoted constructor parameters, call `new`
with named arguments (`new Money(amount: 500, currency: 'USD')`) rather than
positionally.

**Why:** Same-typed constructor parameters are easy to transpose positionally; naming them at
construction removes that whole class of silent bugs.

## Put positional arguments before named ones

Mix styles by listing all positional arguments first, then the named ones
(`f($a, $b, verbose: true)`); never place a positional argument after a named one.

**Why:** A positional argument following a named argument is a fatal error, so the ordering
rule keeps mixed call sites valid.
