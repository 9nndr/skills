---
parent-skill: query-optimization
purpose: examples
layer: 2
load-when: Agent needs a concrete, contrastive code example
---
<!-- generated: do not edit — source: knowledge/atoms/performance/query-optimization/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Canonical Example: Turn a scanning, deep-paged report query into an indexed seek

_An admin report lists recent orders for a status, paginated. It is slow: it
scans the table, sorts in memory, and pages with a large OFFSET._

## GOOD

```sql version=8.0
-- index supports the filter + sort; keyset paging seeks instead of scanning
CREATE INDEX idx_orders_status_id ON orders (status, id);

-- page forward from the last id seen; bound the page size
SELECT id, customer_id, total, created_at
  FROM orders
 WHERE status = ?           -- bound parameter, sargable
   AND id < ?               -- keyset cursor, not OFFSET
 ORDER BY id DESC
 LIMIT 20;
-- EXPLAIN: type: range   key: idx_orders_status_id   no filesort
```

## Edge Cases

### Whitelisted dynamic sort column

_When: The UI lets the user sort by an allowed column_

```php version=8.1
$sort = ['created_at', 'total'][$request->integer('sort')] ?? 'created_at';
$sql  = "SELECT id, total FROM orders WHERE status = ? ORDER BY {$sort} DESC LIMIT 20";
// column chosen from an allow-list; the value stays bound
```

### MySQL 5.7 without EXPLAIN ANALYZE

_When: The server is 5.7_

```sql version=5.7
EXPLAIN SELECT id FROM orders WHERE status = ? ORDER BY id DESC LIMIT 20;
-- read rows/key; no measured ANALYZE timing on 5.7
```

## BAD

```sql version=8.0
-- no supporting index, SELECT *, deep OFFSET, interpolated status
SELECT *
  FROM orders
 WHERE status = '$status'          -- injectable, and scans the table
 ORDER BY created_at DESC
 LIMIT 20 OFFSET 100000;           -- reads and discards 100k rows
-- EXPLAIN: type: ALL, Using filesort
```

## WHY

The good version adds a composite index matching the filter and sort, uses keyset
paging so deep pages seek instead of scanning, selects only needed columns, and
binds the status — EXPLAIN shows a range scan with no filesort. The wrong version
has no usable index (full scan + filesort), pages with a huge OFFSET that reads
and throws away 100k rows, and interpolates input (SQL injection).
