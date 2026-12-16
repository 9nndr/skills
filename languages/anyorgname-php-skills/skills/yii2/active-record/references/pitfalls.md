---
parent-skill: active-record
purpose: pitfalls
layer: 2
load-when: Agent hits a subtle bug or unexpected behavior
---
<!-- generated: do not edit — source: knowledge/atoms/yii2/active-record/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Pitfalls: Yii2 Active Record

## Unsafe attributes are silently dropped on load()

Calling `$model->load($_POST)` only sets attributes marked safe in `rules()`; attributes without a validation rule are silently ignored.

**Why:** Yii2 mass-assignment respects the safe attribute list, so a missing rule looks like data is being lost.

**Fix:** Add a validation rule (or the `safe` validator) for every attribute that should accept mass-assigned input.

## Accessing a relation in a loop causes N+1 queries

Reading `$model->relation` inside a `foreach` runs a separate query for every iteration.

**Why:** Lazy loading fires per access, so a list of N rows triggers N extra queries and slow pages.

**Fix:** Eager-load the relation up front with `->with('relation')` before iterating.

## save() returning false without checking errors

A record silently fails to persist because `save()` returned false on a validation error that was never checked.

**Why:** save() runs validation and returns false rather than throwing, so unchecked failures pass unnoticed.

**Fix:** Check the boolean result of `save()` and read `$model->errors` to surface the validation failure.
