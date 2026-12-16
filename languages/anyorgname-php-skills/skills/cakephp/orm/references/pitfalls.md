---
parent-skill: orm
purpose: pitfalls
layer: 2
load-when: Agent hits a subtle bug or unexpected behavior
---
<!-- generated: do not edit — source: knowledge/atoms/cakephp/orm/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Pitfalls: CakePHP ORM

## Lazy association access triggers N+1 queries

Accessing `$row->association` inside a loop without `contain()` runs one extra query per row.

**Why:** The ORM lazily loads each association on demand, so a list of N parents silently fires N additional queries.

**Fix:** Add the association to `contain()` in the original query so related rows load in a batched query.

## patchEntity silently drops fields not marked accessible

Fields absent from the entity's `$_accessible` map are silently ignored by `newEntity()`/`patchEntity()`, so an expected column is never saved.

**Why:** The write appears to succeed, but the guarded field keeps its old value with no error, producing confusing data bugs.

**Fix:** Add the intended field to `$_accessible` (or pass it via `accessibleFields`) while keeping sensitive columns locked down.

## A Query object is lazy and executes only on iteration

A query returned by `find()` is not run until it is iterated, counted, or turned into a result with `all()`/`toArray()`/`first()`.

**Why:** Developers expect `find()` to hit the database immediately and are surprised when conditions added later still apply, or when nothing seems to run.

**Fix:** Materialize the query explicitly with `->all()`, `->toArray()`, `->first()`, or by iterating it once you have finished building.
