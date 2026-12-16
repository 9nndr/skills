---
parent-skill: mysql-indexing
purpose: examples
layer: 2
load-when: Agent needs a concrete, contrastive code example
---
<!-- generated: do not edit — source: knowledge/atoms/databases/mysql-indexing/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Canonical Example: A covering composite index that EXPLAIN confirms

_A dashboard lists a user's recent paid orders. The query filters by user and
status and sorts by date, and it runs on every page load._

## GOOD

```sql version=8.0
-- equality columns first, range/sort column last; selected cols included
CREATE INDEX idx_orders_user_status_created
    ON orders (user_id, status, created_at, total);

EXPLAIN
SELECT created_at, total
  FROM orders
 WHERE user_id = ? AND status = 'paid'
 ORDER BY created_at DESC
 LIMIT 20;
-- type: ref   key: idx_orders_user_status_created   Extra: Using index
```

## Edge Cases

### Range predicate must come after equality columns

_When: The query filters user_id by equality but created_at by range_

```sql version=8.0
-- (user_id, created_at) works; putting a range column before an
-- equality column would strand the equality filter
CREATE INDEX idx_orders_user_created ON orders (user_id, created_at);
SELECT * FROM orders
 WHERE user_id = ? AND created_at >= ?;
```

### MySQL 5.7 without EXPLAIN ANALYZE

_When: The server is 5.7, so only estimate-based EXPLAIN is available_

```sql version=5.7
EXPLAIN SELECT created_at FROM orders
 WHERE user_id = ? AND status = 'paid';
-- read rows/key columns; no ANALYZE timing on 5.7
```

## BAD

```sql version=8.0
-- range/sort column first strands the equality filters; SELECT * defeats coverage
CREATE INDEX idx_orders_created ON orders (created_at);
SELECT * FROM orders
 WHERE user_id = ? AND status = 'paid'
 ORDER BY created_at DESC;
-- EXPLAIN: type: ALL (full scan), Using filesort
```

## WHY

The good index leads with the equality columns (`user_id`, `status`), puts the
sort column next, and includes `total` so the read is covered — EXPLAIN shows
`Using index` and no filesort. The wrong index leads with the range/sort column,
so neither equality filter can seek, and `SELECT *` forces a row lookup even if
coverage were possible, leaving a full scan plus filesort.
