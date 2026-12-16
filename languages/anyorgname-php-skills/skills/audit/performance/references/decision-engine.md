---
parent-skill: performance
purpose: decision-engine
layer: 1
load-when: Agent must choose between implementation approaches
---
<!-- generated: do not edit — source: knowledge/atoms/audit/performance/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Decision Engine: Performance Audit

> Walk this engine before choosing an implementation path.

## Decision Tree

```text
Where does the measured cost come from — repeated queries in a loop, a slow scan
from a missing index, recomputation on every request, or PHP-runtime config?

├── an expensive stable result is recomputed every request: → Raise a caching AUD-PERF finding citing the hot path, size impact by frequency times
cost, state an invalidation plan, and set remediation to databases/redis.

├── EXPLAIN shows a full scan on a filtered column: → Raise a missing-index AUD-PERF finding citing the query and the EXPLAIN plan, and set
remediation to add the index in a migration.

├── the same query runs once per item in a collection: → Raise an N+1 AUD-PERF finding citing the loop and query, estimate the multiplier, and
set remediation to eager-load the relation via the ORM.

└── the cost is PHP-runtime config, not a query or code path: → Raise an opcache/runtime AUD-PERF finding citing the ini directive and its value, and
recommend enabling and sizing opcache for production.

```

## Priority Matrix

| Rank | Option | Choose when | Avoid when |
| --- | --- | --- | --- |
| 1 | Fix N+1 queries on high-traffic paths first | A measured N+1 multiplies queries on a frequently-hit endpoint and the fix is a<br>one-line eager-load, giving a large, cheap win. | The loop runs on a rarely-used admin path with a tiny collection, where the query<br>count barely changes. |
| 2 | Enable and size opcache next | Opcache is off or thrashing in production, a config-only change that speeds up every<br>request with near-zero code risk. | Opcache is already enabled and correctly sized, making further config tuning a<br>marginal gain. |
| 3 | Add caching for stable hot results after root-cause fixes | A hot result is expensive and stable, the root-cause query is already efficient, and<br>a clear invalidation strategy exists. | The underlying query is itself pathological (N+1, full scan) or the data changes<br>constantly, making the cache stale and complex. |

## Decision Table

| Condition | Action | Verify |
| --- | --- | --- |
| EXPLAIN on a frequently-run query shows a full table scan because a WHERE or JOIN<br>column has no supporting index. | Raise a missing-index AUD-PERF finding citing the query and EXPLAIN, and set<br>remediation to add a migration creating the index on the filtered column. | The finding includes the EXPLAIN output and the plan switches from a full scan to an<br>index lookup after the index is added. |
| The debug bar or query log shows the same query repeated per iteration because a lazy<br>relation is accessed inside a loop over a collection. | Raise an N+1 AUD-PERF finding citing the loop and query at path:line, estimate queries<br>as 1 + N, and set remediation to eager-load the relation. | The finding cites path:line and the query count drops from 1 + N to a small constant<br>after eager loading in a local reproduction. |
| The production runtime reports opcache.enable=0 or opcache_get_status() returns false,<br>so PHP recompiles every file on every request. | Raise an opcache AUD-PERF finding with the observed directive value, and recommend<br>opcache.enable=1 with adequate memory and validate_timestamps=0 in production. | The finding records the observed ini value and opcache_get_status() reports enabled<br>with a healthy hit rate after the change. |
| A hot query selects all columns (including large TEXT/BLOB) but the code path only<br>reads a few, inflating IO and memory per row. | Raise an over-fetch AUD-PERF finding citing the query, and recommend selecting only<br>the needed columns and covering indexes where they help. | The finding cites path:line and the payload/row size and query time drop after<br>restricting the selected columns. |
| A profiler shows an expensive query or computation with stable inputs running on<br>nearly every request (config, catalogue aggregate, rendered fragment). | Raise a caching AUD-PERF finding citing the hot path, size impact by request frequency<br>times per-call cost, state a TTL or invalidation, and link databases/redis. | The finding cites path:line with a timing, and the cached path shows a large drop in<br>per-request cost after caching with the stated invalidation. |
