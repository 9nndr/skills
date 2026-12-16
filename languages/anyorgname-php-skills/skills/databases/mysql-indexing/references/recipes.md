---
parent-skill: mysql-indexing
purpose: recipes
layer: 2
load-when: Agent follows a step-by-step procedure within the skill
---
<!-- generated: do not edit — source: knowledge/atoms/databases/mysql-indexing/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Recipes: MySQL Indexing

## Recipe: Add Index

1. Run `EXPLAIN` (or `EXPLAIN ANALYZE` on MySQL 8) on the slow query and note the
`type`, `key`, and `rows` columns to see whether a full scan is happening.
   - Verify: `type` is `ALL` and `rows` is large, confirming the query lacks a usable index.
2. Build a composite index listing equality columns first, then the range or sort
column, and include selected columns to make it covering where cheap:
`CREATE INDEX idx_orders_user_status_created ON orders (user_id, status, created_at)`.
   - Verify: The index columns match the query's WHERE, JOIN, and ORDER BY usage in leftmost-prefix order.
3. Re-run EXPLAIN to confirm `type` improved to `ref`/`range` and `key` names the
new index, then time the query to verify a real latency win before shipping.
   - Verify: EXPLAIN reports the new index in `key`, `rows` dropped sharply, and wall-clock time fell.
