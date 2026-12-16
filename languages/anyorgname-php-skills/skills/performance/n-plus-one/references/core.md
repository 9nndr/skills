---
parent-skill: n-plus-one
purpose: core
layer: 2
load-when: Agent needs the mental model and key abstractions
---
<!-- generated: do not edit — source: knowledge/atoms/performance/n-plus-one/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Core guidance: N+1 Query Problem

## Use withCount and aggregates instead of counting in a loop

When you only need a count or sum of a relation per parent, use an aggregate
(`withCount`, `withSum`, or a grouped subquery) rather than loading the children
and counting them in PHP.

**Why:** Loading full child collections just to count them wastes memory and queries; a
single aggregate query returns the number directly.

## Choose a JOIN when you filter or sort by the relation

Prefer eager loading for simple "load children of these parents"; use an explicit
JOIN when you must filter, sort, or paginate the parents by a related column,
since eager loading cannot express those cross-table predicates efficiently.

**Why:** Eager loading batches child rows but runs after the parent query, so a WHERE on
a child column still needs a JOIN to filter parents in the database.

## Eager load nested and multiple relations together

For chained access (post -> author -> profile), eager load the whole path
(`with('author.profile')`) and list every relation the view touches, so no
deeper level re-introduces an N+1.

**Why:** Eager loading only the first level leaves the deeper access lazy, so the N+1
simply moves one relation down the chain.

## Constrain eager-loaded columns and keys

When eager loading, select only the columns the view needs and always include
the foreign/local key the relation joins on, so the batch query stays small and
the ORM can still match children to parents.

**Why:** Loading full rows for a large relation trades one problem (query count) for
another (row and memory bloat); omitting the join key silently breaks matching.
