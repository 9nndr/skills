---
name: n-plus-one
description: >-
  Detect and eliminate N+1 query patterns across ORMs — eager loading, batching, and JOINs — so a
  loop over parents stops firing one query per child. Use when the user wants to decide between
  eager loading a relation (`with`/`fetch join`), batching IDs into an `IN (...)`, or a single JOIN
  to collapse N+1 queries; the user sees a query-count profiler (Debugbar, Telescope, Clockwork)
  reporting hundreds of near-identical SELECTs on one request; the user loops over a collection of
  records and accesses a related model inside the loop, firing a separate query for each row.
  Keywords: n-plus-one, performance, eager-loading, orm, eloquent, doctrine, query-count,
  lazy-loading, sql.
license: MIT
metadata:
  author: php-skills/maintainers
  skillSchemaVersion: 2
  version: 1.0.0
  tier: '1'
  pack: performance
  status: stable
  maturity: stable
  trust:
    score: 1
    label: production-ready
    policy: activate-freely
  lifecycle: active
  review-by: '2027-06-01'
  php: '>=7.4'
  tags:
    - n-plus-one
    - performance
    - eager-loading
    - orm
    - eloquent
    - doctrine
    - query-count
    - lazy-loading
    - sql
    - caching
    - memory
    - aggregate
  related:
    - laravel/eloquent-relationships
    - performance/opcache
    - performance/query-optimization
  quality:
    score: 100
    display: 100 / 100
    computed-at: deterministic
---

<!-- generated: do not edit — source: knowledge/atoms/performance/n-plus-one/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# N+1 Query Problem

## When to use

- The user wants to decide between eager loading a relation (`with`/`fetch join`),
batching IDs into an `IN (...)`, or a single JOIN to collapse N+1 queries.
- The user sees a query-count profiler (Debugbar, Telescope, Clockwork) reporting
hundreds of near-identical SELECTs on one request.
- The user loops over a collection of records and accesses a related model inside
the loop, firing a separate query for each row.

## When NOT to use

- Do not restructure code that already fetches everything in one set-based query
or JOIN; there is no per-row query to eliminate.
- Do not apply N+1 fixes when you load a single parent and access its relation
once — there is no loop, so there is no N+1.

## Core guidance

- **Detect N+1 automatically, do not eyeball it** — Enable lazy-loading detection in non-production (Eloquent
`Model::preventLazyLoading()`, a Doctrine query logger, or a profiler assertion)
so an accidental N+1 fails tests instead of shipping.
- **Eager load the relations a loop will touch** — When you will iterate a collection and read a relation, eager load it up front —
Eloquent `Model::with('relation')`, Doctrine `fetch join` or a `setFetchMode`
batch — so the ORM issues one extra query for all children, not one per row.

## Quick recipe

1. Reproduce the page with a query profiler or an `enableQueryLog`/query-logger
assertion and confirm the count scales with the number of parent rows. (verify: Query count grows roughly linearly as you add parent rows, confirming an N+1.)
2. Add eager loading for every relation (and nested path) the loop or view touches,
constraining columns and including join keys — e.g. `Post::with('author:id,name')`. (verify: The relations resolve from the eager-loaded batch with no per-row query.)
3. Re-run the profiler to confirm the count dropped to a small constant, then enable
lazy-loading prevention in tests so the N+1 cannot silently return. (verify: Query count is now O(1) in parent rows and a regression test fails if lazy access reappears.)

## Best practices

- When you only need a count or sum of a relation per parent, use an aggregate
(`withCount`, `withSum`, or a grouped subquery) rather than loading the children
and counting them in PHP
- Prefer eager loading for simple "load children of these parents"; use an explicit
JOIN when you must filter, sort, or paginate the parents by a related column,
since eager loading cannot express those cross-table predicates efficiently
- For chained access (post -> author -> profile), eager load the whole path
(`with('author.profile')`) and list every relation the view touches, so no
deeper level re-introduces an N+1
- When eager loading, select only the columns the view needs and always include
the foreign/local key the relation joins on, so the batch query stays small and
the ORM can still match children to parents

## Anti-patterns

| Anti-pattern | Why it fails | Do instead |
| --- | --- | --- |
| Caching the N+1 result instead of removing the N+1 | Caching hides the symptom for warm hits but leaves the underlying query storm on every miss and invalidation. | Fix the query with eager loading first, then add caching on top if the corrected<br>query is still hot. |
| Relying on lazy loading inside a render loop | Lazy loading defers the query to first access, which inside a loop means one query per element. | Eager load every relation the loop will read before iterating, and turn on<br>lazy-loading prevention so accidental lazy access is caught. |
| Loading every row into PHP to filter in memory | Pulling every row hydrates thousands of objects, so you swap a query problem for a memory and CPU problem. | Push filters, joins, and aggregates into the database query and eager load only<br>the needed relations and columns. |

See [references/anti-patterns.md](references/anti-patterns.md).

## Common mistakes

1. **Calling count() on a relation inside a loop** — Using `$parent->children()->count()` per row runs a separate `SELECT COUNT(*)`
for every parent — an N+1 of aggregate queries. Fix: Use `withCount('children')` so counts arrive in one aggregate query, then read
the resulting attribute in the loop.
2. **Filtering a relation in the loop re-triggers N+1** — Calling a filtered relation query inside the loop (`$post->comments()->where(...)->get()`)
bypasses the eager-loaded collection and runs a fresh query per parent. Fix: Eager load with a constraint (`with(['comments' => fn($q) => $q->where(...)])`) or
filter the loaded collection in memory instead of re-querying inside the loop.
3. **N+1 hidden in a template or serializer, not the controller** — A relation accessed in a Blade/Twig loop or an API resource/serializer fires a
lazy query per row even though the controller looks clean. Fix: Eager load in the query that feeds the view, and enable lazy-loading detection so
a relation touched in a template without eager loading fails fast.
4. **A huge IN() batch is its own performance problem** — Eager loading tens of thousands of parents builds one `WHERE id IN (...)` with a
massive list that can blow query-size limits or plan poorly. Fix: Chunk the parents (`chunk`/`lazy`) so each batch eager loads a bounded slice, and
page large result sets instead of loading them all at once.

## Version notes

- **Eloquent lazy-load prevention landed in Laravel 8.43+ on PHP 7.4+** (PHP >=7.4) — `Model::preventLazyLoading()` is available from Laravel 8.43 (PHP 7.4+); earlier
versions and other ORMs rely on a query logger or profiler assertion to catch
N+1. The eager-loading APIs (`with`, `load`, `withCount`) exist across supported
Laravel versions.

## Security

- **N+1 on user-controlled sizes is a DoS amplifier** — Treat an N+1 whose N is driven by user input (page size, filter breadth, nested
API includes) as a denial-of-service risk: bound the page size and the allowed
include depth, and validate them at the boundary.

## Testing

- Activation and decision behavior are verified in `eval/scenarios/performance/n-plus-one.yaml`.
- Enable lazy-loading detection in non-production (Eloquent
`Model::preventLazyLoading()`, a Doctrine query logger, or a profiler assertion)
so an accidental N+1 fails tests instead of shipping.

## Additional resources

- [references/anti-patterns.md](references/anti-patterns.md)
- [references/core.md](references/core.md)
- [references/examples.md](references/examples.md)
- [references/pitfalls.md](references/pitfalls.md)
- [references/recipes.md](references/recipes.md)
- [references/version-differences.md](references/version-differences.md)

## Knowledge graph

**Related:** [laravel/eloquent-relationships](../../laravel/eloquent-relationships/SKILL.md), [performance/opcache](../../performance/opcache/SKILL.md), [performance/query-optimization](../../performance/query-optimization/SKILL.md)  

<!-- graph-fragment: graph/fragments/performance/n-plus-one.yaml -->
