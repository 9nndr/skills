---
parent-skill: query-optimization
purpose: pitfalls
layer: 2
load-when: Agent hits a subtle bug or unexpected behavior
---
<!-- generated: do not edit — source: knowledge/atoms/performance/query-optimization/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Pitfalls: SQL Query Optimization

## Caching masks a slow query until the cache misses

Wrapping a slow, unindexed query in a cache makes warm requests fast but leaves
every cold start, deploy, or invalidation exposed to the full slow query — often
a thundering herd.

**Why:** Caching hides the symptom without fixing the query, so load spikes on every cache miss.

**Fix:** Fix the query (index, rewrite) first, then cache; on top, add TTL jitter and a
single-flight lock so a miss cannot stampede the database.

## EXPLAIN on an empty or tiny table misleads you

Running EXPLAIN against a dev database with a handful of rows shows a fast plan
even when production with millions of rows will pick a different, slow plan.

**Why:** The optimizer's choices depend on table statistics, so an unrepresentative dataset gives an unrepresentative plan.

**Fix:** Test EXPLAIN against production-scale data (a copy or realistic seed) and run
`ANALYZE TABLE` so statistics reflect real cardinality.

## OFFSET pagination gets slower the deeper you page

`LIMIT 20 OFFSET 100000` must read and discard 100,000 rows before returning 20,
so page latency grows linearly with page number even with an index.

**Why:** OFFSET does not skip work in the storage engine; it scans and throws away the skipped rows.

**Fix:** Switch to keyset/seek pagination on an indexed, ordered column
(`WHERE id < :lastId ORDER BY id DESC LIMIT 20`) so each page seeks directly.

## OR across different columns can defeat the index

A predicate like `WHERE email = ? OR phone = ?` often cannot use a single index
and falls back to a full scan, even when both columns are individually indexed.

**Why:** One index cannot satisfy an OR that spans two different columns, so the optimizer may scan the whole table.

**Fix:** Rewrite as a `UNION` of two indexed single-column queries, or add an index the
optimizer can use via index merge, and confirm with EXPLAIN.
