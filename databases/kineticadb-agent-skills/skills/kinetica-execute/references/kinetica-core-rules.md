# Kinetica SQL Core Rules

Kinetica SQL is **PostgreSQL-compatible**. Use standard PostgreSQL syntax, functions,
and behavior as your baseline. The deviations below **override** PostgreSQL behavior.
When no Kinetica-specific rule exists, fall back to PostgreSQL.

## PostgreSQL Baseline — What Works As-Is

These PostgreSQL features work in Kinetica without modification:
- Standard `SELECT`, `WHERE`, `GROUP BY`, `HAVING`, `ORDER BY`
- `INNER JOIN`, `LEFT OUTER JOIN`, `RIGHT OUTER JOIN`, `FULL OUTER JOIN`, `CROSS JOIN`, `[LEFT] SEMI JOIN`
- `UNION [ALL]`, `INTERSECT [ALL]`, `EXCEPT [ALL]`
- Window functions: `ROW_NUMBER`, `RANK`, `DENSE_RANK`, `LAG`, `LEAD`, `NTILE`, `FIRST_VALUE`, `LAST_VALUE`
- `CASE WHEN`, `COALESCE`, `NULLIF`, `CAST`
- Standard aggregate functions: `COUNT`, `SUM`, `AVG`, `MIN`, `MAX`, `STDDEV`, `VAR`
- CTEs with `WITH ... AS (...)`, including `WITH RECURSIVE`
- Subqueries (correlated and non-correlated)
- `LIKE`, `IN`, `BETWEEN`, `EXISTS`, `IS NULL`
- Standard math: `ROUND`, `ABS`, `CEIL`, `FLOOR`, `MOD`, `POWER`, `SQRT`, `LOG`, `EXP`
- Standard string: `UPPER`, `LOWER`, `TRIM`, `SUBSTRING`, `CONCAT`, `||`, `LENGTH`, `REPLACE`, `LPAD`, `RPAD`
- `EXTRACT(part FROM datetime)`, `DATE_TRUNC('unit', ts)`, `NOW()`

## Highest Priority Rules — Common Errors

1. **NEVER nest aggregate functions** — `SUM(COUNT(*))`, `AVG(LAG(...))`, `MAX(AVG(...))` will fail with "Aggregate expressions cannot be nested". Always use CTEs to separate window functions from aggregates.
2. **Case-sensitive identifiers** — `"UserID"` ≠ `"userid"`. Verify column names against DDL.
3. **DO NOT subtract timestamps** — `ts1 - ts2` fails. Use `DATEDIFF('unit', start, end)`.
   Also: **never numeric-cast a temporal value** — `LONG`/`INT`/`DOUBLE` return the *year*
   for a temporal literal, so the predicate silently matches every row. See rules 12–13.
4. **NEVER use backticks** — only ANSI double quotes (`"`) for identifiers.
5. **ALWAYS fully-qualify table names** — `"schema"."table"` format.
6. **ST_DISTANCE takes exactly 3 arguments** — `ST_DISTANCE(geom1, geom2, solution)`.
7. **WITH RECURSIVE supported** — use `WITH RECURSIVE cte AS (base UNION ALL recursive) SELECT ...`. No infinite-recursion guard — ensure your recursive query terminates.
8. **No trailing semicolons** — omit `;` at end of queries.
9. **Default LIMIT 100** — always append unless user specifies otherwise.
10. **Cannot ORDER BY array columns** — columns with type `array<...>` (shown by `describe-table`) cannot appear in `ORDER BY`. To sort by an array element, index it: `ORDER BY "col"[1]`. To sort rows containing arrays, use a non-array column instead.
11. **Version-specific limits** — `ANALYZE TABLE`, `ALTER TABLE ... SET SHARD KEY`, and a handful of catalog tables / column names do not exist in 7.2.x. Before suggesting any of those, see [version-quirks.md](version-quirks.md) for the supported alternatives.
12. **NEVER numeric-cast a temporal value** — verified silent data corruption on 7.2.3.19: `LONG(TIMESTAMP '2016-12-01 00:00:00')` returns **2016** (the year), so `WHERE "ts" >= LONG(TIMESTAMP '...')` matches **every row in the table** and raises nothing. This is a **documented-contract violation** — `LONG()` is specified to return epoch milliseconds for `TIMESTAMP`/`DATETIME` input — and it fires only on a **bare literal**: `LONG(col)`, `LONG(NOW())`, and any wrapped expression return correct epoch millis. That is exactly why the pattern survives review: it passes a `NOW()` spot-check, then silently returns everything once a literal appears. `INT()`/`DOUBLE()` on temporal input are undocumented and equally unreliable (`DOUBLE("ts")` on a `TIMESTAMP` column = **0**, `DOUBLE(NOW())` = **2026**). Use `MSECS_SINCE_EPOCH()` if you truly need epoch millis. There is never an upside — write `WHERE "ts" >= TIMESTAMP '2026-07-22 13:30:00'` or `WHERE "ts" >= NOW() - INTERVAL '10' DAY`. (Bare epoch integers like `"ts" >= 1753190400000` do compare *correctly* on both types, but write temporal literals anyway — an epoch number is unreviewable and invites the `LONG()` reflex.)
    **Type mapping (`TIMESTAMP` is a false friend):** Kinetica `DATETIME` ≡ PostgreSQL `TIMESTAMP` — calendar datetime, `YYYY-[M]M-[D]D [H]H24:MI:SS[.mmm]`, native base type **`string`** + `datetime` property (the default choice). Kinetica `TIMESTAMP` = epoch timestamp, native base type **`long`** + `timestamp` property, **no PostgreSQL equivalent**. `DATE`/`TIME` match PostgreSQL. **Both are fully temporal in SQL** — the docs say both are "stored and processed in the same way", and `DATE_TRUNC`, `EXTRACT`, `DATEDIFF`, `INTERVAL` math, and `TIMESTAMP '...'` comparison all work on either.
    **Reading the type:** `describe-table`'s `type` field identifies neither — a `DATETIME` column reports as `string` and a `TIMESTAMP` column as `long`. Only the `properties` list (`datetime` / `timestamp`) marks a column temporal; a `long` with neither is a raw epoch integer, the sole case for `EPOCH_MSECS_TO_DATETIME`. `information_schema` reports **PostgreSQL** type names (`timestamp without time zone` for `DATETIME`, `bigint` for `TIMESTAMP`).
13. **Filter temporal columns with a half-open range, not equality on a derived value** (performance; all forms return correct rows) — measured on a 49-partition, 1M-row table: `WHERE "ts" >= TIMESTAMP '…' AND "ts" < TIMESTAMP '…'` scheduled **8** work units, `WHERE DATE_TRUNC('MONTH',"ts") = TIMESTAMP '…'` scheduled **59** (7.4× the work), and `EXTRACT(YEAR…) AND EXTRACT(MONTH…)` scheduled **20** (2.5×). Notably `CAST("ts" AS DATE) >= DATE '…'`, `DATEDIFF(…) >= 0`, and even `LONG("ts") >= <epoch>` **still pruned** (8 units) — the optimizer inverts range-preserving transforms, so a cast in a `WHERE` clause is not automatically a pruning bug. Bare column against literal bounds remains the best default: fastest measured, clearest, and never dependent on the optimizer. Truncate in `SELECT`/`GROUP BY` (`DATE_TRUNC`/`TIME_BUCKET` — a cast is **not** a truncation), never as a filter equality. Full data: [datetime-handling.md](datetime-handling.md).

## Nested Aggregates — Mandatory CTE Pattern

This is the #1 source of errors. Kinetica **strictly prohibits** any nesting:

```sql
-- WRONG — will always fail
SELECT AVG(STXY_DISTANCE("X", "Y",
    ST_MAKEPOINT(LAG("X") OVER (...), LAG("Y") OVER (...)), 1))
FROM "tracking"."positions"

-- CORRECT — separate into CTEs
WITH "step1" AS (
    SELECT *,
        LAG("X") OVER (PARTITION BY "id" ORDER BY "ts") AS "prev_X",
        LAG("Y") OVER (PARTITION BY "id" ORDER BY "ts") AS "prev_Y"
    FROM "tracking"."positions"
),
"step2" AS (
    SELECT *,
        STXY_DISTANCE("X", "Y", ST_MAKEPOINT("prev_X", "prev_Y"), 1) AS "dist"
    FROM "step1"
    WHERE "prev_X" IS NOT NULL
)
SELECT AVG("dist") AS "avg_distance" FROM "step2"
LIMIT 100
```

## Date/Time — Kinetica Differences

> **Read [datetime-handling.md](datetime-handling.md) before writing any query that
> filters or buckets a temporal column.** Its rules are verified against a live 7.2.x
> instance. The worst failure mode returns *every row in the table* with no error:
> `LONG()` applied to a temporal literal yields the **year**, so `>= LONG(TIMESTAMP
> '2016-12-01 00:00:00')` compares against `2016`.
> The rules in one line each: never numeric-cast a temporal value (rule 12); `DATETIME` ≡
> PostgreSQL `TIMESTAMP` while Kinetica `TIMESTAMP` is a long-backed epoch timestamp
> with no PostgreSQL equivalent — but **both are fully temporal** (rule 12); keep the
> filter with a half-open range on the column rather than equality on a derived value —
> measured 7.4× the work for `DATE_TRUNC(col) = …` (rule 13); truncate with
> `DATE_TRUNC`/`TIME_BUCKET` in `SELECT`/`GROUP BY`, never a cast.

**Use these instead of PostgreSQL timestamp arithmetic:**

| Function | Description | PostgreSQL Equivalent |
|----------|-------------|---------------------|
| `DATEDIFF([unit,] begin, end)` | Difference in unit; `unit` **optional, default `DAY`** — arg order never changes | `EXTRACT(EPOCH FROM end - begin)` |
| `DATEADD('unit', amount, datetime)` | Add interval | `datetime + INTERVAL '...'` |
| `TIME_BUCKET(width, ts[, offset[, base]])` | Bucket timestamps; width in **ms** or `INTERVAL` | `date_bin()` (PG14+) |
| `DATE_BUCKET(width, ds[, offset[, base]])` | Bucket dates; width in **days** or `INTERVAL` | — |
| `DAYOFWEEK(date)` | 1=Sunday...7=Saturday | `EXTRACT(DOW)` is 0=Sunday |
| `DAYNAME(date)` | Full name ('Monday') | `to_char(date, 'Day')` |
| `EPOCH_MSECS_TO_DATETIME(ms)` | Epoch ms → datetime | `to_timestamp(ms/1000)` |
| `EPOCH_SECS_TO_DATETIME(secs)` | Epoch secs → datetime | `to_timestamp(secs)` |
| `MSECS_SINCE_EPOCH(ts)` | datetime → epoch ms | — |

Units: MILLISECOND, SECOND, MINUTE, HOUR, DAY, WEEK, MONTH, QUARTER, YEAR
(`MICROSECOND` is accepted by **`DATEADD` only** — verified: `DATEDIFF('MICROSECOND',…)`
and `DATE_TRUNC('MICROSECOND',…)` both fail with `Invalid value 'MICROSECOND' specified`.)

**INTERVAL syntax:** `INTERVAL '30' MINUTE`, `INTERVAL '1' DAY`

## Kinetica-Specific Functions

| Function | Description |
|----------|-------------|
| `SELECT * EXCLUDE (col1, col2)` | Remove columns from wildcard |
| `IF(expr, true_val, false_val)` | Ternary (PostgreSQL uses CASE only) |
| `DECODE(expr, match1, val1, ..., default)` | Pattern matching |
| `NVL(expr, default)` / `NVL2(expr, not_null, null_val)` | Null handling |
| `REMOVE_NULLABLE(expr)` | Removes nullable wrapper from derived columns |
| `CONTAINS(text_col, search)` | Substring search (TRUE/FALSE) |
| `REGEXP_LIKE(col, 'pattern', 'i')` | Regex match. `'i'` = case-insensitive |
| `DIFFERENCE(s1, s2)` | Soundex comparison (0-4, 4=best) |
| `EDIT_DISTANCE(s1, s2)` | Levenshtein distance |
| `FILTER_BY_STRING(...)` | Specialized string filtering |
| `PRODUCT(col)` | Product of values (aggregate) |
| `RATIO_TO_REPORT(col)` | Ratio of value to sum (aggregate) |
| `ARRAY_AGG(col)` / `ARRAY_AGG_DISTINCT(col)` | Combine values into array |
| `GEODIST(lon1, lat1, lon2, lat2)` | Great-circle distance (meters) |
| `DIST(x1, y1, x2, y2)` | Euclidean distance (degrees) |
| `WIDTH_BUCKET(expr, min, max, count)` | Histogram bucket assignment |

## Type Conversion — Kinetica Shortcuts

| Function | Description |
|----------|-------------|
| `INT(expr)` | Cast to INTEGER |
| `LONG(expr)` | Cast to BIGINT |
| `DOUBLE(expr)` | Cast to DOUBLE |
| `FLOAT(expr)` | Cast to REAL |
| `DECIMAL(expr)` | Cast to DECIMAL (not NUMERIC) |
| `STRING(expr)` | Cast to VARCHAR |
| `ULONG(expr)` | Cast to UNSIGNED BIGINT |
| `VECTOR(expr, dim)` | Cast stringified array to VECTOR |
| `DATETIME(expr)` | Cast to DATETIME — **a cast, not a truncation** (see below) |

Note: `DECIMAL` not `NUMERIC` — max precision 27, max scale 18.

> **Never apply these to a temporal value.** `LONG()` is *documented* to return epoch
> milliseconds for `TIMESTAMP`/`DATETIME` input, but on 7.2.3.19 it silently returns the
> **year** for a bare temporal literal (verified: `LONG(TIMESTAMP '2016-12-01 00:00:00')`
> = `2016`), so a predicate built on it matches every row. `INT()`/`DOUBLE()` on temporal
> input are undocumented. Use `MSECS_SINCE_EPOCH()`. `DATETIME("ts")` on an already-temporal
> column is a verified **no-op** that buckets nothing and only defeats pruning.
> To bucket, use `DATE_TRUNC('DAY', "ts")` / `TIME_BUCKET(INTERVAL '15' MINUTE, "ts")`.
> To filter, compare the bare column to a `TIMESTAMP`/`DATE` literal or `NOW()`
> expression. See rules 12–13 and [datetime-handling.md](datetime-handling.md).

## GROUP BY Extensions

- `ROLLUP`, `CUBE`, `GROUPING SETS` — supported
- `GROUPING(col)` — distinguishes aggregated nulls from generated nulls

## PIVOT / UNPIVOT

```sql
-- Denormalize
SELECT * FROM "table"
PIVOT (SUM("amount") FOR "category" IN ('A', 'B', 'C'))

-- Normalize
SELECT * FROM "table"
UNPIVOT ("value" FOR "category" IN ("col_a", "col_b", "col_c"))
```

## Query Hints (Kinetica-Specific)

| Hint | Purpose |
|------|---------|
| `/* KI_HINT_UPDATE_ON_EXISTING_PK */` | Upsert: update existing rows on PK match |
| `/* KI_HINT_IGNORE_EXISTING_PK */` | Skip duplicate PK rows on INSERT |
| `/* KI_HINT_GROUP_BY_PK */` | Create PK on GROUP BY columns (CTAS) |
| `/* KI_HINT_INDEX(col1, col2) */` | Create indexes on columns (CTAS) |
| `/* KI_SHARD_KEY(col) */` | Define shard key on result (CTAS) |
| `/* KI_HINT_PROJECT_MATERIALIZED_VIEW */` | Use materialized view |
| `/* KI_HINT_SAVE_UDF_STATS */` | Save UDF execution stats |

## ITER Virtual Table

Generate row sequences (no PostgreSQL equivalent):
```sql
SELECT * FROM "table", ITER WHERE ITER.i < 10
```

## Schema Introspection

**information_schema** — standard ANSI catalog:
```sql
SELECT "column_name", "data_type"
FROM "information_schema"."columns"
WHERE "table_schema" = 'my_schema' AND "table_name" = 'my_table'
```

**ki_catalog** — Kinetica-specific system tables (security-filtered per user):

| Table | Purpose |
|-------|---------|
| `ki_catalog.ki_schemas` | All schemas |
| `ki_catalog.ki_objects` | All tables & views with stats |
| `ki_catalog.ki_columns` | All columns with types, properties |
| `ki_catalog.ki_indexes` | Table indexes |
| `ki_catalog.ki_partitions` | Partition info |
| `ki_catalog.ki_obj_stat` | Row/byte counts per object |
| `ki_catalog.ki_tiered_objects` | Tiering info per object |
| `ki_catalog.ki_query_active_all` | Currently running queries (per rank) |
| `ki_catalog.ki_query_history` | History of all SQL statements |
| `ki_catalog.ki_query_span_metrics_all` | Processing metrics per command |
| `ki_catalog.ki_query_workers` | Worker rank status |
| `ki_catalog.ki_load_history` | Data load/export/refresh history |
| `ki_catalog.ki_ingest_file_info` | Files loaded |
| `ki_catalog.ki_datasources` | All data sources |
| `ki_catalog.ki_datasinks` | All data sinks |
| `ki_catalog.ki_users_and_roles` | All users/roles |
| `ki_catalog.ki_role_members` | Role membership |
| `ki_catalog.ki_object_permissions` | All granted privileges |
| `ki_catalog.ki_functions` | All functions (scalar, aggregate, UDF) |
| `ki_catalog.ki_backup_history` | Backup/restore events |
| `ki_catalog.ki_periodic_objects` | Materialized views/procedures with schedules |
| `ki_catalog.ki_kafka_lag_info` | Kafka consumer lag |

## Safety Guidelines

1. **Never execute DROP, DELETE, or TRUNCATE without explicit user confirmation** — always show the statement and ask before running destructive operations
2. **Require WHERE on DELETE and UPDATE** — refuse to generate unfiltered `DELETE FROM` or `UPDATE` without a `WHERE` clause unless the user explicitly says "delete all" or "update all"
3. **Prefer non-destructive alternatives** — use `CREATE OR REPLACE` over `DROP` + `CREATE`, use soft deletes (status column) over `DELETE` when the schema supports it
4. **Never generate GRANT SYSTEM ADMIN or DROP USER** without explicit confirmation — these are high-impact security operations
5. **Never include real credentials in generated SQL** — use placeholders like `'<your-access-key>'` for secrets in CREATE CREDENTIAL, data source configs, etc.
6. **Default to read-only** — when a user's intent is ambiguous, generate SELECT queries, not mutations

## Self-Correction Checklist

1. Any nested aggregates or window-inside-aggregate patterns? → Use CTE
2. Timestamp subtraction? → Use DATEDIFF
2a. **Temporal column in `WHERE`?** → Any `LONG()`/`INT()`/`DOUBLE()` around a temporal
    value? **Remove it** — highest-severity item (rule 12). Bound written as a
    `TIMESTAMP '...'`/`DATE '...'` literal or `NOW()` expression rather than a bare
    epoch integer? Column **bare** — no `CAST`/`DATE_TRUNC`/`DATETIME`/`DATEDIFF`
    wrapper? Day filters as half-open ranges? Bucketing via `DATE_TRUNC`/`TIME_BUCKET`,
    not a cast? Read the `describe-table` **`properties`** list, not the `type` field —
    a `DATETIME` column reports as `string` and a `TIMESTAMP` column as `long`.
2b. **Time filter matched every row?** → Signature of a numeric-cast bound (rule 12).
    Sanity-check the count against the table's `COUNT(*)` before trusting a large result.
3. ST_DISTANCE has 3 args?
4. All identifiers double-quoted and case-correct?
5. LIMIT applied?
6. Column names verified against schema?
7. Any destructive operation (DROP/DELETE/TRUNCATE)? → Confirm with user first
8. ORDER BY or `get-records --sort-by` on an array column? → Check `describe-table` output — columns with type `array<...>` cannot be used. Remove them or index: `ORDER BY "col"[1]`
