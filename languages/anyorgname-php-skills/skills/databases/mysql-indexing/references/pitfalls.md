---
parent-skill: mysql-indexing
purpose: pitfalls
layer: 2
load-when: Agent hits a subtle bug or unexpected behavior
---
<!-- generated: do not edit — source: knowledge/atoms/databases/mysql-indexing/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Pitfalls: MySQL Indexing

## Wrapping the indexed column in a function kills the index

A predicate like `WHERE DATE(created_at) = '2026-07-02'` or
`WHERE LOWER(email) = ?` makes the query non-sargable, so MySQL scans every row
even though `created_at` or `email` is indexed.

**Why:** The optimizer cannot match a stored index value against a computed expression, so it abandons the index.

**Fix:** Rewrite as a sargable range (`created_at >= '2026-07-02' AND created_at < '2026-07-03'`),
store a normalized column, or add a functional/generated-column index on the expression.

## Type mismatch causes a silent implicit cast and full scan

Comparing an indexed numeric column to a quoted string (`WHERE user_id = '42'`)
or a VARCHAR column to a number forces an implicit type conversion that
disables the index.

**Why:** MySQL casts one side per row to make the types match, which prevents an index seek.

**Fix:** Bind parameters with the correct PHP type so the driver sends a matching SQL
type, and align column types across joined tables (both INT, or both VARCHAR
with the same collation).

## Redundant and duplicate indexes slow writes

Keeping an index on `(a)` alongside `(a, b)` is redundant — the composite
already covers `a` — and every duplicate index adds write overhead and storage
with no read benefit.

**Why:** InnoDB must update every index on each INSERT/UPDATE/DELETE, so unused or
redundant indexes tax writes and inflate the buffer pool footprint.

**Fix:** Drop the redundant single-column index, audit with a tool such as
pt-duplicate-key-checker, and keep only indexes that a real query plan uses.

## Composite index in the wrong column order is dead weight

An index on `(status, created_at)` does nothing for `WHERE created_at > ?` with
no `status` filter, because the query does not use the leftmost prefix.

**Why:** The B-tree is ordered by the first column, so a query that skips it cannot seek into the index.

**Fix:** Order composite columns by usage — equality predicates first, then the range or
sort column — and add a separate index for queries that filter only on the
trailing column.
