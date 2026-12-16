---
parent-skill: query-optimization
purpose: recipes
layer: 2
load-when: Agent follows a step-by-step procedure within the skill
---
<!-- generated: do not edit — source: knowledge/atoms/performance/query-optimization/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Recipes: SQL Query Optimization

## Recipe: Tune Query

1. Enable the slow query log (or read performance_schema), aggregate with a tool
like pt-query-digest, and pick the query with the highest total time.
   - Verify: You have one specific slow statement ranked by frequency x duration.
2. EXPLAIN the query against production-scale data; add a composite/covering index
for a scan, make predicates sargable, trim `SELECT *`, and replace deep OFFSET
paging with keyset paging.
   - Verify: EXPLAIN `type` improves to `ref`/`range`, `rows` drops sharply, and no filesort remains.
3. Re-run the workload and confirm latency and rows-examined dropped. If the now-lean
query is still hot, add a TTL cache with jitter and single-flight protection;
otherwise stop.
   - Verify: Measured p95 latency for the query fell and, if cached, a cache miss no longer stampedes the database.
