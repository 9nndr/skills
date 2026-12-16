---
parent-skill: query-optimization
purpose: anti-patterns
layer: 1
load-when: Agent needs to avoid known bad patterns
---
<!-- generated: do not edit — source: knowledge/atoms/performance/query-optimization/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Anti-patterns: SQL Query Optimization

| Anti-pattern | Why it fails | Do instead |
| --- | --- | --- |
| Running COUNT(*) over a huge table for every page | An exact count scans the whole matching set, often costing more than fetching the page itself. | Use keyset pagination without a total, show an approximate count (e.g. from<br>`information_schema` or a cached estimate), or a "load more" UI that needs no total. |
| Optimizing by guesswork instead of the slow log | The bottleneck is rarely where intuition says; only the slow log or profiler shows the real cost. | Enable the slow query log or performance_schema, rank by total time, and optimize<br>the measured top offender. |
| Scaling hardware to hide a missing index | A missing index makes cost grow with data, so scaling up only delays the same wall at higher spend. | EXPLAIN the query and add the correct index or rewrite it before considering a<br>larger instance. |
