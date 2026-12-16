---
parent-skill: n-plus-one
purpose: pitfalls
layer: 2
load-when: Agent hits a subtle bug or unexpected behavior
---
<!-- generated: do not edit — source: knowledge/atoms/performance/n-plus-one/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Pitfalls: N+1 Query Problem

## Calling count() on a relation inside a loop

Using `$parent->children()->count()` per row runs a separate `SELECT COUNT(*)`
for every parent — an N+1 of aggregate queries.

**Why:** The relation method triggers a fresh count query each iteration instead of reusing loaded data.

**Fix:** Use `withCount('children')` so counts arrive in one aggregate query, then read
the resulting attribute in the loop.

## Filtering a relation in the loop re-triggers N+1

Calling a filtered relation query inside the loop (`$post->comments()->where(...)->get()`)
bypasses the eager-loaded collection and runs a fresh query per parent.

**Why:** The `()` method call builds a new query builder, so the already-loaded relation is ignored.

**Fix:** Eager load with a constraint (`with(['comments' => fn($q) => $q->where(...)])`) or
filter the loaded collection in memory instead of re-querying inside the loop.

## N+1 hidden in a template or serializer, not the controller

A relation accessed in a Blade/Twig loop or an API resource/serializer fires a
lazy query per row even though the controller looks clean.

**Why:** The N+1 lives where the relation is read, which is often the view layer, so it hides from a query scan of the controller.

**Fix:** Eager load in the query that feeds the view, and enable lazy-loading detection so
a relation touched in a template without eager loading fails fast.

## A huge IN() batch is its own performance problem

Eager loading tens of thousands of parents builds one `WHERE id IN (...)` with a
massive list that can blow query-size limits or plan poorly.

**Why:** Collapsing N+1 into a single query helps, but an unbounded IN list becomes a slow or rejected query of its own.

**Fix:** Chunk the parents (`chunk`/`lazy`) so each batch eager loads a bounded slice, and
page large result sets instead of loading them all at once.
