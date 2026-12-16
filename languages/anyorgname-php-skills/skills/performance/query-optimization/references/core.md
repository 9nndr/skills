---
parent-skill: query-optimization
purpose: core
layer: 2
load-when: Agent needs the mental model and key abstractions
---
<!-- generated: do not edit — source: knowledge/atoms/performance/query-optimization/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Core guidance: SQL Query Optimization

## Batch round-trips instead of looping single statements

Collapse a loop of single-row INSERT/UPDATE/SELECT into one set-based statement
(multi-row INSERT, `WHERE id IN (...)`, or a JOIN update) to cut network
round-trips.

**Why:** Each statement pays a client-server round-trip; batching amortizes that latency,
which dominates when the per-row work is tiny.

## Cache hot, expensive reads after the query is already lean

Once a query is indexed and rewritten, cache the result (Redis/APCu) only for
reads that are hot and tolerate slight staleness, always with a TTL and an
invalidation-on-write path.

**Why:** Caching a still-unindexed query hides the cost until a cache miss; caching a lean
hot read removes repeat work without masking a design flaw.

## Use keyset pagination for deep pages

Replace `LIMIT ? OFFSET N` on large tables with keyset (seek) pagination —
`WHERE id < ? ORDER BY id DESC LIMIT ?` — so deep pages do not scan and discard
N rows.

**Why:** `OFFSET N` still reads and throws away the first N rows, so latency grows with
page depth; keyset paging seeks straight to the next slice.

## Select only the columns you use

Replace `SELECT *` with the explicit columns the code reads, so the query can be
covered by an index and transfers less data over the wire.

**Why:** Fetching unused columns blocks covering indexes and inflates result size, memory,
and network time for no benefit.
