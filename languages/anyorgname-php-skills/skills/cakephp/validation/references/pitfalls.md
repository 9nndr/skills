---
parent-skill: validation
purpose: pitfalls
layer: 2
load-when: Agent hits a subtle bug or unexpected behavior
---
<!-- generated: do not edit — source: knowledge/atoms/cakephp/validation/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Pitfalls: CakePHP Validation

## Confusing requirePresence with notEmpty

Adding only `requirePresence` still lets an empty string through, and adding only `notEmpty` still lets a missing key through.

**Why:** The two checks answer different questions (key exists vs value is non-empty), so relying on one alone leaves a gap.

**Fix:** Combine `requirePresence` and the appropriate `notEmpty*` rule when a field must be both present and filled.

## Ignoring the save return value hides validation failures

Calling `save()` and ignoring its return lets a validation or rule failure pass silently, so nothing is persisted but the code continues.

**Why:** Both validators and application rules signal failure by returning false and populating entity errors; not checking looks like success.

**Fix:** Branch on the boolean result (or use `saveOrFail` where an exception is appropriate) and read `getErrors()` on failure.

## Uniqueness placed in the Validator never runs at save

A uniqueness check written into the shape Validator does not have database access at marshalling time and cannot reliably enforce uniqueness.

**Why:** The Validator runs before persistence and outside the save transaction, so it races with concurrent inserts and may pass invalid data.

**Fix:** Move uniqueness to `buildRules()` with `isUnique`, backed by a database unique index.
