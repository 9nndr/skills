---
parent-skill: query-optimization
purpose: version-differences
layer: 3
load-when: Agent targets a specific PHP/framework version
---
<!-- generated: do not edit — source: knowledge/atoms/performance/query-optimization/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Version Differences: SQL Query Optimization

## Notes

- **EXPLAIN ANALYZE and better optimizer tools in MySQL 8** _(PHP >=7.4)_ — MySQL 8.0 adds `EXPLAIN ANALYZE` (real measured execution), a cost-based
optimizer trace, and hash joins; MySQL 5.7 offers only estimate-based EXPLAIN and
no hash join. `performance_schema` slow-query data is available on both.
