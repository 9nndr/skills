---
parent-skill: strategy-preserve-public-api
purpose: pitfalls
layer: 2
load-when: Agent hits a subtle bug or unexpected behavior
---
<!-- generated: do not edit — source: knowledge/atoms/ai-rules/strategy-preserve-public-api/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Pitfalls: Strategy — Preserve Public API

## Narrowing a return type or throwing new exceptions

Narrowing a return type, returning null where a value was guaranteed, or throwing
a new exception type breaks callers even with an unchanged signature.

**Why:** Callers coded to the old return and error contract will fail on the new one,
though nothing about the declared signature looks different.

**Fix:** Keep the return shape and error behavior callers rely on, and introduce any new
behavior through a separate method or an opt-in flag.

## Reordering parameters silently breaks callers

Reordering existing parameters keeps the arity the same, so positional calls still
compile but now pass values into the wrong slots.

**Why:** The break is invisible at call sites and surfaces only as wrong runtime behavior,
making it especially hard to trace.

**Fix:** Leave existing parameters in place and add new ones at the end as optional, or
introduce a new method rather than reordering.

## Tightening a parameter type rejects valid callers

Making a public parameter type stricter — from a broad type to a narrow one —
rejects arguments that were previously accepted.

**Why:** Existing callers that passed the broader type now hit a type error, so a change
meant as a safety improvement becomes a break.

**Fix:** Keep the accepted input type at least as wide as before, and validate the
narrower requirement inside the method instead of in the signature.
