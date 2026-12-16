---
parent-skill: mysql-indexing
purpose: version-differences
layer: 3
load-when: Agent targets a specific PHP/framework version
---
<!-- generated: do not edit — source: knowledge/atoms/databases/mysql-indexing/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Version Differences: MySQL Indexing

## Notes

- **EXPLAIN ANALYZE and invisible indexes arrived in MySQL 8** _(PHP >=7.4)_ — MySQL 8.0 adds `EXPLAIN ANALYZE` (real timed execution), descending indexes,
functional indexes, and invisible indexes for safe rollout; MySQL 5.7 has only
the estimate-based `EXPLAIN`.
