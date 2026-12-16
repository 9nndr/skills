---
parent-skill: mysql-indexing
purpose: core
layer: 2
load-when: Agent needs the mental model and key abstractions
---
<!-- generated: do not edit — source: knowledge/atoms/databases/mysql-indexing/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Core guidance: MySQL Indexing

## Use a covering index to skip the table read

When a hot query selects only a few columns, add every selected and filtered
column to one index so the query is answered entirely from the index. EXPLAIN
shows `Using index` when the read is covered.

**Why:** A covering index avoids the second lookup into the clustered row (the bookmark
lookup), which is often the dominant cost on large InnoDB tables.

## Use a prefix index for long text columns

For long VARCHAR/TEXT columns, index a leading prefix (`INDEX (url(191))`)
instead of the whole value, choosing a length that keeps selectivity high
while staying inside the index key-length limit.

**Why:** Full indexes on long strings bloat the index and can exceed the 3072-byte
InnoDB key limit; a well-chosen prefix keeps the index small and fast.

## Keep predicates sargable so the index applies

Write predicates so the indexed column stands alone on one side: prefer
`WHERE created_at >= '2026-01-01'` over `WHERE YEAR(created_at) = 2026`, and
avoid wrapping the column in a function or a leading-wildcard `LIKE '%foo'`.

**Why:** Applying a function to the column, or a leading wildcard, forces MySQL to
evaluate every row, so it cannot use the index range — the query is
non-sargable.

## Index high-selectivity columns, not low-cardinality flags

Index columns whose values are highly selective (many distinct values, like
`email` or `user_id`). Avoid a standalone index on a low-cardinality column
such as a boolean `is_active` — the optimizer usually ignores it.

**Why:** An index only pays off when it eliminates most rows; a two-value column matches
roughly half the table, so scanning is cheaper than the index round-trip.
