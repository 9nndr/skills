# Kinetica Date/Time Handling — Correctness Rules

Temporal predicates are a top source of **silently wrong results** in Kinetica SQL:
the worst failure mode returns *every row in the table* instead of raising an error,
so it reads as a successful query and gets reported as fact.

Claims here are backed by **measurement on a live 7.2.3.19 instance**, by
**docs.kinetica.com**, or both — see *Verification status* and *Sources* at the bottom,
which state exactly which. Anything inferred, untested, or undocumented is marked inline.

This file covers **how to write predicates and buckets against temporal columns**.
For the full function catalog see [timeseries-functions.md](timeseries-functions.md).

## Rule 0 — The two temporal types, and why `TIMESTAMP` is a false friend

Kinetica's temporal type names do **not** line up with PostgreSQL's:

| SQL type | PostgreSQL equivalent | Native base type | Size | Format / range |
|----------|----------------------|------------------|------|----------------|
| `DATETIME` | **`TIMESTAMP`** | **`string`** + `datetime` property | 8 B | `YYYY-[M]M-[D]D [H]H24:MI:SS[.mmm]`, `1000-01-01 00:00:00.000` … `2900-12-31 23:59:59.999` |
| `TIMESTAMP` | **none** | **`long`** + `timestamp` property | 8 B | ms since epoch; `-30610224000000` … `29379542399999` |
| `DATE` | `DATE` | `string` + `date` property | 4 B | `YYYY-[M]M-[D]D`, `1000-01-01` … `2900-12-31` |
| `TIME` | `TIME` | `string` + `time` property | 4 B | `[H]H24:MI:SS[.mmm]` |

The base types, sizes, formats and ranges above are from Kinetica's own
[Date/Time Types](https://docs.kinetica.com/content/time_series/types) page: `DATETIME`
"is valid only for string columns", `TIMESTAMP` "is valid only for 'long' columns".

`DATETIME` ≡ PostgreSQL `TIMESTAMP` is an equivalence of *role*, not of limits — both
verified on 7.2.3.19:

- **Sub-millisecond precision is silently discarded.**
  `CAST('2016-05-18 13:45:30.123456' AS DATETIME)` → `2016-05-18 13:45:30.123`.
  No warning. PostgreSQL keeps microseconds, so porting µs-precision data **loses data
  quietly** — the one difference here that can corrupt values rather than raise.
- **The year range is enforced on `DATETIME`, loudly.** `1000-01-01 00:00:00` and
  `2900-12-31 23:59:59.999` are accepted; `0999-12-31` and `2901-01-01` both fail with
  `Invalid year: … valid range: [1000-2900]`. PostgreSQL's range is far wider.
- **But `CAST(… AS DATE)` does not enforce it — in expressions only.** Of the paths
  measured, all three that *store* a value reject out-of-range years, as do the other
  conversions tested. `CAST(… AS DATE)` is the only exception found, and only as a
  computed value:

  | Path | 7.2.3.19 behavior |
  |------|-------------------|
  | `CAST('0999-12-31' AS DATE)` | **`0999-12-31`** — accepted, no error |
  | `CAST('2901-01-01' AS DATE)` | **`2901-01-01`** — accepted; even `9999-12-31` passes |
  | `YEAR(CAST('0999-12-31' AS DATE))` | **`999`** — the out-of-range value is usable |
  | `DATE('0999-12-31')` | `Invalid year: 999 … valid range: [1000-2900]` |
  | `CAST('0999-12-31 00:00:00' AS DATETIME)` | `Invalid year: 999 … valid range: [1000-2900]` |
  | `CAST('25:00:00' AS TIME)` | `Invalid hour: 25 … valid range: [0-23]` |
  | `INSERT INTO t("d") VALUES ('0999-12-31')` | `field 'd' (type date) … invalid year: 999` |
  | `INSERT INTO t("d") VALUES (CAST('2901-01-01' AS DATE))` | `Invalid year: 2901 …` |
  | `/insert/records` with `"d": "0999-12-31"` | `field 'd' (type date) … invalid year: 999` |

  So an out-of-range date **cannot be persisted** — storage validates on all three paths
  measured, including through the cast. What it *can* do is flow through a query as a
  computed value: comparisons, `YEAR()`, and grouping keys will all happily operate on a
  year-999 date derived by `CAST`. The practical risk is a filter or bucket built from
  cast literals, not corrupt stored data. Note the contrast with `CAST(… AS TIME)`,
  which does validate — this is specific to `DATE`, not to casting in general.

Treat it as "this is the column type a PostgreSQL user reaches for", not as a drop-in
guarantee when porting schemas.

The **PostgreSQL mapping** is not stated in the docs — it comes from the database's own
type catalog, which carries a `pg_typename` column:

```sql
SELECT "name", "sql_typename", "pg_typename" FROM ki_catalog.ki_datatypes
WHERE "name" IN ('datetime','date','time')
-- datetime -> sql_typename 'timestamp without time zone', pg_typename 'timestamp'
```

There is **no `timestamp` row in `ki_datatypes` at all**, consistent with `TIMESTAMP`
not being a distinct base type — it is a `long` carrying the `timestamp` property, which
is exactly why it has no PostgreSQL counterpart.

### Identifying which one you have

**In `describe-table` output, the `type` field never says "temporal" for either one.**
A `DATETIME` column reports as a **string**; a `TIMESTAMP` column reports as a **long**:

```
describe-table, DATETIME column:
  { "name": "pickup_datetime", "type": "string", "properties": ["data","datetime","nullable"] }
                                        ^^^^^^^^                        ^^^^^^^^^^
describe-table, TIMESTAMP column:
  { "name": "eventtime",       "type": "long",   "properties": ["data","timestamp"] }
                                        ^^^^^^                          ^^^^^^^^^^^
              type is misleading for both  ->  the `properties` list is the only signal
```

| Surface | `DATETIME` column | `TIMESTAMP` column | Plain epoch `BIGINT` |
|---------|-------------------|--------------------|----------------------|
| `describe-table` type | **`string`** | **`long`** | `long` |
| `describe-table` properties | **`datetime`** | **`timestamp`** | *(neither)* |
| `information_schema.columns.data_type` | `timestamp without time zone` | **`bigint`** | `bigint` |
| `ki_datatypes.name` via `column_type_oid` | `datetime` | `long` | `long` |

**So the `type` field alone tells you nothing.** Always read the `properties` list: a
`datetime` or `timestamp` property means the column is temporal and needs no conversion.
Only a `long` with *neither* property is a raw integer epoch column — the sole case for
`EPOCH_MSECS_TO_DATETIME`.

Note `information_schema` reports **PostgreSQL** type names, and its column names come
back uppercase (`DATA_TYPE`). Filtering it for `'DATETIME'`/`'TIMESTAMP'` matches
nothing — a false "no temporal columns here" result.

### The rule that actually matters

**Both types are fully temporal in SQL.** The docs say timestamp data may be ingested
as numeric epoch millis or as string literals and that "both of these types [are] stored
and processed in the same way" once in the system. Verified on a long-backed
`TIMESTAMP` column: `DATE_TRUNC`, `TIME_BUCKET`, `EXTRACT`, `DATEDIFF`,
`NOW() - INTERVAL`, and `TIMESTAMP '...'` literal comparison all work.

The storage difference is an *internal representation*, never a reason to write integer
math. Rules 1–5 apply to both types identically; Rule 0 only affects which type you'd
**pick in DDL** — use `DATETIME` unless you specifically want epoch semantics.

## Rule 1 — Never numeric-cast a temporal value (verified silent data corruption)

**This is the one that destroys results without erroring.** Measured on a 1,000,000-row
table, a `LONG()`-wrapped bound silently matched every row:

| Predicate | Rows matched | |
|-----------|-------------:|--|
| `"eventtime" >= TIMESTAMP '2016-12-01 00:00:00'` | 419,623 | correct |
| `"eventtime" >= '2016-12-01 00:00:00'` (string) | 419,623 | correct |
| `"eventtime" >= 1480550400000` (epoch int) | 419,623 | correct |
| `"eventtime" >= LONG(TIMESTAMP '2016-12-01 00:00:00')` | **1,000,000** | **WRONG — every row, no error** |

Same on a `DATETIME` column: `>= LONG(TIMESTAMP '2015-01-01 00:00:00')` returned all
478,843 rows where the correct answer was 276,210.

The cause: **`LONG()` on a bare temporal literal returns the year.**
`LONG(TIMESTAMP '2016-12-01 00:00:00')` = `2016`, so the predicate is effectively
`"eventtime" >= 2016`, which every epoch-millis value satisfies.

### It is a documented-contract violation, not a grey area

The [conversion functions](https://docs.kinetica.com/content/sql/query/conversion-functions)
reference specifies `LONG()` on temporal input:

> "Converts the given `expr` to `BIGINT` type; **if `expr` is a `TIMESTAMP` or `DATETIME`
> type, the value will be the number of milliseconds since the epoch**"

So this is a **bug in 7.2.3.19**, not unspecified behavior. It fires *only* on a **bare
temporal literal** — any wrapping expression restores the documented result:

| Expression | Returns | |
|------------|---------|--|
| `LONG(TIMESTAMP '2016-12-01 00:00:00')` | **`2016`** | **bug — bare literal** |
| `LONG(TIMESTAMP '2016-12-01 00:00:00' + INTERVAL '0' SECOND)` | `1480550400000` | correct |
| `LONG(CAST('2016-12-01 00:00:00' AS DATETIME))` | `1480550400000` | correct |
| `LONG(DATE_TRUNC('SECOND', TIMESTAMP '2016-12-01 00:00:00'))` | `1480550400000` | correct |
| `LONG("some_datetime_column")` | `1480550400000` | correct |
| `MSECS_SINCE_EPOCH(TIMESTAMP '2016-12-01 00:00:00')` | `1480550400000` | correct |

That is the signature of a constant-folding fault: the bare literal is reduced to its
string form and `LONG()` parses the leading digits (`2016`), while any surrounding
expression forces genuine temporal typing.

**Single-statement repro** — the same instant, one query, two answers from `LONG()`:

```sql
SELECT LONG(TIMESTAMP '2016-12-01 00:00:00')              AS "lit",       -- 2016          (wrong)
       MSECS_SINCE_EPOCH(TIMESTAMP '2016-12-01 00:00:00') AS "expected",  -- 1480550400000
       LONG("dt")                                         AS "from_col"   -- 1480550400000 (right)
FROM (SELECT CAST(TIMESTAMP '2016-12-01 00:00:00' AS DATETIME) AS "dt") AS "t"
```

No table required — the derived table stands in for a real column, and the bug
reproduces identically (verified).

All three result columns are typed `long` — the type is right, the *value* is wrong.
Reproduced through both the Node SDK and raw `/execute/sql` REST, so it is server-side,
not a client artifact. **Worth reporting to Kinetica** — this query is the whole report.

### `INT()` and `DOUBLE()` are worse: undocumented and also wrong

The reference specifies **no** date/time behavior for `INT()` or `DOUBLE()`, so these
results are unspecified rather than contract violations — but they are just as unusable,
and `DOUBLE()` fails in two *different* ways:

| Expression | Returns | |
|------------|---------|--|
| `INT(TIMESTAMP '2016-12-01 00:00:00')` | **`2016`** | the year |
| `DOUBLE(TIMESTAMP '2016-12-01 00:00:00')` | **`2016`** | the year |
| `LONG(DATE '2016-12-01')` | **`2016`** | the year |
| `DOUBLE("ts")` on a **`TIMESTAMP`** column | **`0`** | **zero** — not even the year |
| `DOUBLE("dt")` on a **`DATETIME`** column | **`2016`** | the year — a *different* wrong answer |
| `DOUBLE(NOW())` | **`2026`** | the year, where `LONG(NOW())` is correct epoch ms |

Note the two column rows: `DOUBLE()` is wrong on both temporal types but wrong in
**different ways** — `0` on a long-backed `TIMESTAMP`, the year on a string-backed
`DATETIME`. This is the one place in this file where Rule 0's storage difference leaks
into observable behavior. It means you cannot recognise the bug by a single signature:
a suspicious `0` and a suspicious `2016` are the same defect. `LONG()` on either column
is correct (epoch ms) — only the literal form is broken.

### Why it survives code review

Because `LONG()` is *right* in the cases people spot-check. `LONG(NOW() - INTERVAL '10'
DAY)` returns the true ms value and matches the correct form row-for-row; so does
`LONG(column)`. The pattern passes review with `NOW()`, ships, and then silently returns
the whole table the first time someone substitutes a literal.

**There is no upside.** Numeric-casting never buys anything on a temporal value — the
bare comparison is shorter *and* always right:

```sql
-- WRONG (fragile at best, whole-table at worst)
WHERE "time" >= LONG(NOW() - INTERVAL '10' DAY)
WHERE "ts"   >= LONG(TIMESTAMP '2016-12-01 00:00:00')

-- CORRECT
WHERE "time" >= NOW() - INTERVAL '10' DAY
WHERE "ts"   >= TIMESTAMP '2016-12-01 00:00:00'
```

Never numeric-cast a temporal column, literal, or expression — on either type. If you
genuinely need epoch millis, use `MSECS_SINCE_EPOCH()`: documented, and verified correct
on every input above.

### Integer epoch bounds: they work, but don't write them

Verified: `"col" >= 1480550400000` returns the **correct** rows against both `DATETIME`
and `TIMESTAMP` columns — Kinetica coerces the integer as epoch millis. This is *not* a
silent-failure case.

Avoid them anyway, for readability rather than correctness: an epoch literal is
unreviewable (nobody can see that `1480550400000` is the intended date), and it invites
exactly the `LONG()` reflex above. Write `TIMESTAMP '2016-12-01 00:00:00'`.

`EPOCH_MSECS_TO_DATETIME(ms)` / `MSECS_SINCE_EPOCH(ts)` are for crossing between a
temporal type and a **plain integer** column — a `long` with neither the `datetime` nor
`timestamp` property (see Rule 0). A `TIMESTAMP` column is *not* that case.

**Beware misleading schema notes.** A column comment or CLAUDE.md line reading
`time — epoch ms` may describe the JSON wire value or `TIMESTAMP`'s internal storage.
Neither means "this is a `BIGINT`, do integer math on it." Check `describe-table`
type **and properties**.

## Rule 2 — Express temporal filters as a range, not as equality on a derived value

This is a **performance** rule: every form below returns the identical, correct rows.
What differs is how much of the table the engine touches.

**Measured on a purpose-built fixture** — 1,000,000 rows, `PARTITION BY INTERVAL ("ts")
1 MONTH` (49 partitions), all seven predicates selecting the same 20,572 rows, 5 reps
each, plus an **unpartitioned twin holding identical data as a control**. The metric is
`scheduled_tasks` from `ki_catalog.ki_query_span_metrics_all` — the work units the engine
scheduled, a direct measure of pruning rather than a timing proxy:

| Predicate on the partition key | tasks | vs bare | scan ms | pruned? |
|--------------------------------|------:|--------:|--------:|---------|
| `"ts" >= TIMESTAMP '2022-06-01 00:00:00' AND "ts" < …` | **8** | 1.0× | 20 | yes |
| `"ts" >= DATE '2022-06-01' AND "ts" < DATE '2022-07-01'` | **8** | 1.0× | 16 | yes |
| `DATEDIFF('MILLISECOND', TIMESTAMP '…', "ts") >= 0 AND …` | **8** | 1.0× | 25 | yes |
| `CAST("ts" AS DATE) >= DATE '2022-06-01' AND …` | **8** | 1.0× | 31 | yes |
| `LONG("ts") >= 1654041600000 AND LONG("ts") < …` | **8** | 1.0× | 20 | yes |
| `EXTRACT(YEAR FROM "ts")=2022 AND EXTRACT(MONTH FROM "ts")=6` | **20** | 2.5× | 31 | **partial** |
| `DATE_TRUNC('MONTH', "ts") = TIMESTAMP '2022-06-01 00:00:00'` | **59** | **7.4×** | 48 | **no** |

On the unpartitioned control **every** variant scheduled 8 tasks, which is what makes the
above attributable to partition elimination rather than expression cost. Task counts had
**zero variance** across all 5 reps of all 14 combinations.

### What this actually means

The optimizer is smarter than the usual "never wrap the column" folklore. It can invert
**range-preserving** transforms to derive partition bounds — a `CAST` to `DATE`, a
`LONG()` to epoch millis, even `DATEDIFF` against constants all still prune. What it
cannot do is recover bounds from:

- **equality on a derived value** — `DATE_TRUNC('MONTH', "ts") = …` is *semantically* a
  range but written as an equality on a folded expression: **7.4× the work**;
- **component extraction** — `EXTRACT(YEAR …) AND EXTRACT(MONTH …)` discards ordering,
  leaving only partial elimination: **2.5×**.

So the durable guidance is about **shape**, not about touching the column:

```sql
-- FAST — a half-open range against the column
WHERE "ts" >= TIMESTAMP '2022-06-01 00:00:00' AND "ts" < TIMESTAMP '2022-07-01 00:00:00'
WHERE "ts" >= DATE '2022-06-01' AND "ts" < DATE '2022-07-01'

-- SLOW — equality on a derived value (7.4x work here)
WHERE DATE_TRUNC('MONTH', "ts") = TIMESTAMP '2022-06-01 00:00:00'

-- SLOW — component extraction (2.5x work here)
WHERE EXTRACT(YEAR FROM "ts") = 2022 AND EXTRACT(MONTH FROM "ts") = 6
```

Writing the bare column against literal bounds is still the best default: it is the
fastest form measured, it is the clearest to read, and it never depends on the optimizer
inverting anything. But if you see `CAST(...)` in a `WHERE` clause, that alone is not a
pruning bug — check the *shape* of the predicate first.

`scan ms` and `tasks` are separate costs: `CAST` kept all 8 tasks yet still ran ~1.5×
slower than bare, i.e. per-row expression overhead with pruning fully intact.

### Replicated on a second and third, different fixture

To check the result was not an artifact of one table shape, the whole measurement was
repeated on a table differing in **key type, partition granularity and selectivity**:
`TIMESTAMP` (long-backed) key, `PARTITION BY INTERVAL 1 WEEK` → **210 partitions**,
filter selecting 4,800 rows (0.48%) instead of 20,572 (2%). It was then replicated a
**third** time on real demo data: a monthly-partitioned copy of `demo.nyctaxi` (1M rows,
`TIMESTAMP` key, heavily skewed distribution — only **19 of ~78 nominal months contain
rows**), filter selecting 55,190 rows (5.5%), with the unpartitioned original as its own
control (flat 16 tasks on every variant, zero variance over 3 reps).

| Predicate | Fixture 1 · 49 monthly · `DATETIME` | Fixture 2 · 210 weekly · `TIMESTAMP` | Fixture 3 · 19 live monthly · `TIMESTAMP` |
|-----------|------------------------------------:|-------------------------------------:|-------------------------------------------:|
| bare range | 8 (1.0×) | 12 (1.0×) | 16 (1.0×) |
| `CAST("ts" AS DATE)` range | 8 (1.0×) | 12 (1.0×) | 16 (1.0×) |
| `DATEDIFF(...)` range | 8 (1.0×) | 12 (1.0×) | 16 (1.0×) |
| `LONG("ts")` range | 8 (1.0×) | 12 (1.0×) | 16 (1.0×) |
| `EXTRACT(...)` components | 20 (**2.5×**) | 67 (**5.6×**) | 18 (**1.1×**) |
| `DATE_TRUNC(...) =` equality | 59 (**7.4×**) | 235 (**19.6×**) | 37 (**2.3×**) |

**The ordering is identical in all three**, and it holds for both a string-backed
`DATETIME` key and a long-backed `TIMESTAMP` key — so Rule 0's storage difference has no
bearing on pruning. The *magnitude* scales with partition count: more partitions means
more to lose when elimination fails, so `DATE_TRUNC` equality runs 2.3× at ~19 live
partitions, 7.4× at 49, and **19.6×** at 210. Treat the multipliers as a lower bound on
a wide table, not a ceiling.

Two things fixture 3 adds:

- **`INTERVAL` partitions materialize only where data lands.** The DDL implied ~78
  monthly ranges but only 19 exist, and the task-count deltas track *live* partitions,
  not the nominal range — so estimate blast radius from the data distribution, not
  the partition clause.
- **An empty window is vacuously consistent.** The first target month chosen had zero
  rows, and every variant "agreed" at `COUNT(*) = 0` — which discriminates nothing.
  Confirm the window is populated before trusting an equivalence measurement.

### Caveats on these numbers

- Three fixtures on 7.2.3.19, all 1M rows, differing in key type (`DATETIME` vs
  `TIMESTAMP`), partition count (49 vs 210 vs 19 live), data distribution (uniform vs
  real skewed `demo.nyctaxi` data) and selectivity (2% / 0.48% / 5.5%). The ordering
  replicated exactly in all three; the multipliers grew with partition count. Expect the
  *ranking* to hold and the *ratios* to scale with live-partition count.
- A partition key may be "a column **or column expression**"
  ([Tables](https://docs.kinetica.com/content/concepts/tables)). If a table is partitioned
  by an expression, the prunable predicate is the one matching *that expression* — check
  the DDL first.
- The docs confirm the mechanism — "only those *partitions* whose ranges are within the
  filter criteria will be accessed" — but do not enumerate which expressions preserve it.
  The table above is measurement, not specification, so re-check it after an upgrade.

> **Reproduce it:** any large table with a temporal column works as the source — make
> a monthly-partitioned copy of it (`CREATE TABLE ... PARTITION BY INTERVAL ("<ts_col>")
> PARTITIONS (STARTING AT ('<min date>') INTERVAL (INTERVAL '1' MONTH))`, then
> `INSERT INTO ... SELECT`), keep the unpartitioned original as the control, and run the
> same filter against both. The essential trick is reading `scheduled_tasks` out of
> `ki_catalog.ki_query_span_metrics_all` (joined to `ki_query_history` on `query_id`)
> rather than timing the client — note the span metrics flush **asynchronously**, so
> wait ~20 s after the tagged queries before joining. Pick a populated target window
> first, and always run the unpartitioned control.

## Rule 3 — Truncate with DATE_TRUNC, don't cast

Casting is not truncation — verified on a `DATETIME` column holding
`2009-01-01 00:13:26.000`:

| Expression | Result | |
|------------|--------|--|
| `DATE_TRUNC('DAY', "ts")` | `2009-01-01 00:00:00.000` | truncated, still a datetime |
| `TIME_BUCKET(INTERVAL '15' MINUTE, "ts")` | `2009-01-01 00:00:00.000` | truncated to bucket |
| `CAST("ts" AS DATE)` | `2009-01-01` | **time-of-day silently dropped**, type changed |
| `DATETIME("ts")` | `2009-01-01 00:13:26.000` | **unchanged — a pure no-op wrapper** |

So `DATETIME("ts")` on an already-temporal column buckets nothing whatsoever; it only
hides the column from the optimizer. And `CAST(... AS DATE)` discards the time
component, which is right only if you truly want a `DATE`-typed value.

| Intent | Use | Not |
|--------|-----|-----|
| Bucket to day / hour / minute / second | `DATE_TRUNC('DAY', "ts")` | `CAST("ts" AS DATE)`, `DATETIME("ts")` |
| Bucket to arbitrary width (15 min, 4 hr) | `TIME_BUCKET(INTERVAL '15' MINUTE, "ts")` | manual epoch division |
| Day-level grouping key in a result set | `DATE_TRUNC('DAY', "ts")` | `CAST("ts" AS DATE)` |
| Extract one component as a number | `EXTRACT(HOUR FROM "ts")` | `INT(TO_CHAR("ts",'HH24'))` |

`DATE_TRUNC` parts (per the
[date/time functions](https://docs.kinetica.com/content/sql/query/date-time-functions)
reference): `MILLISECOND`, `SECOND`, `MINUTE`, `HOUR`, `DAY`, `WEEK`, `MONTH`,
`QUARTER`, `YEAR` — all nine verified. `MICROSECOND` is **not** among them:
`DATE_TRUNC('MICROSECOND', …)` fails with `Invalid value 'MICROSECOND' specified`
(as does `DATEDIFF`; only `DATEADD` accepts it).

The part may be written **quoted or bare** — `DATE_TRUNC('SECOND', "ts")` and
`DATE_TRUNC(SECOND, "ts")` both work.

> **Notation warning.** Reference material often writes the choice as
> `DATE_TRUNC('SECOND'|'MINUTE'|'DAY', "ts")`. That `|` is "pick one" shorthand, **not
> SQL** — pasted literally it fails with `Syntax error near "'SECOND'|"`. Write exactly
> one part per call.

Bucket widths are typed: `TIME_BUCKET(width, ts[, offset[, base]])` takes width in
**milliseconds** (or an `INTERVAL`), `DATE_BUCKET(width, ds[, offset[, base]])` in
**days**.

Truncation in the `SELECT` list is fine and expected — Rule 2 is about the `WHERE`
clause. A query can (and usually should) do both:

```sql
SELECT DATE_TRUNC('HOUR', "timestamp") AS "bucket", COUNT(*) AS "n"
FROM "sales"."car_prices"
WHERE "timestamp" >= NOW() - INTERVAL '2' DAY   -- bare column: prunes
GROUP BY "bucket"                                -- truncated: buckets
ORDER BY "bucket"
LIMIT 100
```

## Rule 4 — Literal and bound syntax

| Bound you need | Write it as |
|----------------|-------------|
| Fixed instant | `TIMESTAMP '2026-07-22 13:30:00'` |
| Fixed date | `DATE '2026-07-22'` |
| Relative to now | `NOW() - INTERVAL '10' DAY` |
| Relative, programmatic unit | `DATEADD('DAY', -10, NOW())` |
| Day window (half-open) | `>= DATE '2026-07-22' AND < DATE '2026-07-23'` |

A bare string literal (`"ts" >= '2026-07-22 13:30:00'`) also coerces correctly —
verified row-for-row identical to the `TIMESTAMP` literal form — but the explicit
prefix documents intent, so prefer it.

**`TIMESTAMP '...'` is the only valid literal prefix for an instant.** There is no
`DATETIME '...'` literal, even though `DATETIME` is a valid column type:

```sql
SELECT DATETIME '2026-07-22 13:30:00'
-- ERROR: No enum constant org.apache.calcite.sql.type.SqlTypeName.DATETIME
```

Use `TIMESTAMP '...'` to write an instant literal regardless of whether the target
column is `DATETIME` or `TIMESTAMP` — both accept it.

`INTERVAL` syntax: prefer quoted-value-then-unit, `INTERVAL '30' MINUTE`. The
PostgreSQL-style `INTERVAL '30 minutes'` also works (verified — identical result), but
the canonical form is used throughout Kinetica's own docs, so prefer it for consistency.

## Rule 5 — Never subtract timestamps

`ts1 - ts2` fails in Kinetica. Use `DATEDIFF('unit', start, end)`.

Verified: subtraction fails loudly, so this one cannot bite you silently —
`Cannot apply '-' to arguments of type '<TIMESTAMP(3)> - <TIMESTAMP(3)>'`.

Argument order — documented as **`DATEDIFF([unit,] begin, end)`**, where `unit` is
*optional and defaults to `DAY`*. So there is no separate "2-argument form" with its own
order: omitting the unit changes nothing but the unit. Begin first, end second, positive
when `end > begin`. Verified, including the documented example
`DATEDIFF('2000-10-10', '2000-12-31')` = `82`:

```sql
DATEDIFF('DAY', TIMESTAMP '2016-01-01 00:00:00', TIMESTAMP '2016-01-11 00:00:00')  -- 10
DATEDIFF('DAY', TIMESTAMP '2016-01-11 00:00:00', TIMESTAMP '2016-01-01 00:00:00')  -- -10
DATEDIFF(TIMESTAMP '2016-01-01 00:00:00', TIMESTAMP '2016-01-11 00:00:00')         -- 10
DATEDIFF(TIMESTAMP '2016-01-11 00:00:00', TIMESTAMP '2016-01-01 00:00:00')         -- -10
```

> Some Kinetica reference tables describe the 2-arg form as `DATEDIFF(end, begin)`.
> That is **incorrect** — both the docs and the live instance give `(begin, end)`
> regardless of whether the unit is supplied. `TIMESTAMPDIFF(unit, begin, end)` is
> documented the same way: "how many `unit_type` units need to be added to
> `begin_timestamp` to equal `end_timestamp`".

Prefer a plain range over `DATEDIFF` in a `WHERE` clause — **not** for pruning reasons
(measured: `DATEDIFF(...) >= 0` prunes just as well as a bare range, Rule 2) but because
unit-based `DATEDIFF` windows are easy to get semantically wrong. Measured on the test
fixture, `DATEDIFF('MONTH', TIMESTAMP '2022-06-01 00:00:00', "ts") = 0` matched **41,829**
rows where the intended month held **20,572**. Use `DATEDIFF` to compute durations in the
`SELECT` list; express windows as `"ts" >= <start> AND "ts" < <end>`.

## Pre-flight checklist for any query touching a temporal column

0. **Which type is it?** `DATETIME` = PostgreSQL `TIMESTAMP`; Kinetica `TIMESTAMP` =
   `long` + `timestamp` property, no PostgreSQL equivalent. Both are temporal and take
   temporal operands — the distinction never licenses integer math.
1. Did I run `describe-table` and read the **`properties` list**, not just the type?
   A `TIMESTAMP` column shows `type: long` — only `properties: [..., "timestamp"]`
   distinguishes it from a raw epoch integer. Never infer the type from a JSON response
   value or a schema comment.
2. Is any temporal value wrapped in **`LONG()` / `INT()` / `DOUBLE()`** anywhere?
   Remove it — these return the *year* for literals, silently matching every row.
   On columns, `DOUBLE()` is wrong two different ways: `0` on a `TIMESTAMP` column,
   the *year* on a `DATETIME` one. Highest-severity item.
3. Is the filter a **half-open range** on the column rather than equality on a derived
   value (`DATE_TRUNC(col) = …`) or `EXTRACT` components? Those measurably defeat
   pruning (7.4× / 2.5×); casts and `DATEDIFF` do not (Rule 2).
4. Is every bound a readable temporal value (`TIMESTAMP '...'` / `DATE '...'` / `NOW()`
   expression) rather than a bare epoch integer?
5. Am I bucketing with `DATE_TRUNC` / `TIME_BUCKET` rather than a cast?
6. **Does the row count look suspicious?** A time filter that matches **every row** is
   the signature of a `LONG()`-wrapped bound (Rule 1). Sanity-check the count against
   `COUNT(*)` for the whole table before trusting a "big" result.

## Quick reference — wrong → right

| Wrong | Right | Why |
|-------|-------|-----|
| `"ts" >= LONG(TIMESTAMP '2016-12-01 00:00:00')` | `"ts" >= TIMESTAMP '2016-12-01 00:00:00'` | **`LONG()`/`INT()`/`DOUBLE()` of a temporal literal returns the year (2016) — matches every row, no error** |
| `DOUBLE("ts")` to get a number | `MSECS_SINCE_EPOCH("ts")` | `DOUBLE()` returns **`0`** on a `TIMESTAMP` column but the **year** on a `DATETIME` column, and `2026` on `NOW()` |
| `CAST("d" AS DATE)` to validate a year is in range | check the year explicitly, or use `DATE()` | `CAST(… AS DATE)` accepts `0999-12-31` and `9999-12-31` as computed values; `DATE()`, `CAST(… AS DATETIME)` and every INSERT path enforce `[1000-2900]` |
| `"time" >= LONG(NOW() - INTERVAL '10' DAY)` | `"time" >= NOW() - INTERVAL '10' DAY` | `LONG()` happens to work here, which is why it survives review — drop it anyway |
| `DATETIME("timestamp")` for bucketing | `DATE_TRUNC('MINUTE', "timestamp")` | `DATETIME()` on a temporal column is a verified **no-op** |
| `CAST("bucket_ts" AS DATE)` for bucketing | `DATE_TRUNC('DAY', "bucket_ts")` | cast drops time-of-day and changes the type |
| `DATETIME '2026-07-22 13:30:00'` | `TIMESTAMP '2026-07-22 13:30:00'` | there is no `DATETIME` literal prefix — parse error |
| Reading `describe-table` `type` to decide if a column is temporal | check `properties` for `datetime` / `timestamp` | `DATETIME` reports as `string`, `TIMESTAMP` as `long` |
| `DATEDIFF(end, begin)` when omitting the unit | `DATEDIFF(begin, end)` | `unit` is optional (default `DAY`); the order never changes |
| `DATETIME_BUCKET(ts, INTERVAL ...)` | `TIME_BUCKET(INTERVAL ..., ts)` | `DATETIME_BUCKET` does not exist on 7.2.x |
| `WHERE ... IN ('DATETIME','TIMESTAMP')` on `information_schema` | use `ki_catalog.ki_columns` + `ki_datatypes` | `information_schema` reports PostgreSQL type names |
| `WHERE DATE_TRUNC('DAY',"ts") = DATE '2026-07-22'` | `WHERE "ts" >= DATE '2026-07-22' AND "ts" < DATE '2026-07-23'` | equality on a derived value cost **7.4× the work** when measured |
| `WHERE EXTRACT(YEAR FROM "ts")=2026 AND EXTRACT(MONTH FROM "ts")=7` | `WHERE "ts" >= DATE '2026-07-01' AND "ts" < DATE '2026-08-01'` | component extraction only partially prunes (2.5×) |
| `WHERE DATEDIFF('MONTH', TIMESTAMP 'x', "ts") = 0` as a month filter | `WHERE "ts" >= DATE 'x' AND "ts" < <next month>` | **not equivalent** — matched 41,829 rows where the range matched 20,572 |

## Verification status

Verified against a live 7.2.3.19 instance: the Rule 0 type mapping (via
`ki_datatypes.pg_typename` and the absence of a `timestamp` base type); how each type
surfaces in `describe-table` (`string` vs `long`, with the distinguishing property) and
`information_schema` (`timestamp without time zone` vs `bigint`); the full
numeric-cast matrix in Rule 1 and its row counts; that integer epoch bounds and bare
string literals *do* compare correctly; that `DATE_TRUNC`, `TIME_BUCKET`, `EXTRACT`,
`DATEDIFF` and `INTERVAL` math all work on a long-backed `TIMESTAMP` column; that every
predicate form in Rule 2 returns the *identical* correct count (20,572, seven ways, on
both the partitioned and unpartitioned fixture); the
`DATETIME()` no-op and `CAST(... AS DATE)` time loss; all nine documented `DATE_TRUNC` parts including `MILLISECOND`;
`DATEADD`; loud failure of timestamp subtraction; `DATEDIFF` argument order in both
forms; the missing `DATETIME '...'` literal; the absence of `DATETIME_BUCKET`; and the Rule 2
partition-elimination measurements (`scheduled_tasks` on a purpose-built 49-partition
table against an unpartitioned control, zero variance over 5 reps × 14 combinations,
replicated on a 210-partition weekly fixture and again on a monthly-partitioned copy of
`demo.nyctaxi` with the unpartitioned original as control — zero variance over
3 reps × 14 combinations on the latter, measured 2026-07-26).

**Confirmed by docs.kinetica.com (current `/content/` docs):** all four types' SQL vs
native base type, byte size, format and range; that both timestamp flavors are "stored
and processed in the same way"; `DATEDIFF([unit,] begin, end)` with `unit` optional
(default `DAY`) plus the `= 82` example; `TIMESTAMPDIFF(unit, begin, end)` with `unit`
**required**; `DATE_TRUNC` part list; `TIME_BUCKET` / `DATE_BUCKET` signatures and width
units; the epoch conversion functions; and the absence of any `DATETIME_BUCKET` (three
independent checks: current docs, 7.1 docs, `ki_catalog.ki_functions`).

**Documented but broken on 7.2.3.19:** `LONG()` on a temporal value is specified to
return epoch milliseconds. It does so for columns, `NOW()`, and any wrapped expression,
but returns the **year** for a bare temporal literal — a contract violation worth
reporting upstream (Rule 1).

**Also measured:** `DATETIME` silently truncates sub-millisecond input and enforces the
`[1000-2900]` year range with a hard error, **while `CAST(… AS DATE)` does not enforce it
in expressions** — though all three storage paths measured (SQL `INSERT` with a bare
string, `INSERT` of the cast itself, and `/insert/records`) do reject it, so out-of-range
dates cannot be persisted (Rule 0); `TIMESTAMPDIFF` rejects the 2-argument form
(its `unit` is required, and is a bare keyword — `TIMESTAMPDIFF(DAY, …)`, not quoted);
`DATE_BUCKET(7, <date>)` buckets in days; and `pg_catalog.pg_type` independently reports
`timestamp` at 8 bytes, agreeing with `ki_datatypes`.

Two claims in this file were corrected by later re-verification — the
`CAST(… AS DATE)` year range above, and `DOUBLE()` on a `DATETIME` column returning the
year rather than `0` (Rule 1) — both of which had been stated too broadly from the
`DATETIME`/`TIMESTAMP` cases alone.

**Upstream status of the `LONG()` bug:** the newest documented release line is **7.2.3**,
and its published changelog contains no entry for `LONG()`, type conversion, constant
folding, or date/time literal handling. The bug reproduces on build **7.2.3.19
(2026-07-19)**, so it appears unfixed and unannounced as of that build.

**Undocumented:** `INT()` / `DOUBLE()` on date/time values — no date/time behavior is
specified for them, so those results are unspecified rather than wrong.

**Not stated in the docs:** any PostgreSQL type equivalence. That mapping comes from
`ki_catalog.ki_datatypes.pg_typename`, and is role-equivalence only (see Rule 0).

**Superseded:** earlier drafts of this file called Rule 2 unverified and claimed casts
defeat pruning. Rule 2 is now measured, and that claim was **wrong** — see its table.

**Remaining caveats:**

- Rule 2's *multipliers* come from a single fixture shape (monthly `INTERVAL` partitions
  on a `DATETIME` key, 1M rows, ~2% selectivity). The **ordering** of the variants is the
  transferable result; the ratios will move with partition count, selectivity and volume.
- The docs describe partition elimination but never enumerate which expressions preserve
  it, so Rule 2's table is measurement rather than specification — re-check after an
  upgrade. `EXPLAIN` on 7.2.3.19 does not surface pruning; `scheduled_tasks` in
  `ki_catalog.ki_query_span_metrics_all` is what makes it observable.
- Everything is one build (7.2.3.19). The `LONG()` literal bug in particular is
  undocumented behavior that could change between patch levels.

## Sources

- [Date/Time Types](https://docs.kinetica.com/content/time_series/types) — SQL vs native
  types, base types, sizes, formats, ranges
- [Date/Time Functions](https://docs.kinetica.com/content/sql/query/date-time-functions) —
  `DATEDIFF`, `TIMESTAMPDIFF`, `DATE_TRUNC` parts, `TIME_BUCKET`, `DATE_BUCKET`, epoch
  conversion functions
- [Conversion Functions](https://docs.kinetica.com/content/sql/query/conversion-functions) —
  the `LONG()` epoch-milliseconds contract that Rule 1's bug violates
- [Time Bucketing](https://docs.kinetica.com/content/time_series/time_bucket) and
  [Date Bucketing](https://docs.kinetica.com/content/time_series/date_bucket)
- [Tables](https://docs.kinetica.com/content/concepts/tables) — partition elimination
  ("only those partitions whose ranges are within the filter criteria will be accessed")
  and the partition-key-may-be-an-expression definition
- [Indexes](https://docs.kinetica.com/content/concepts/indexes) — chunk skip index on
  partition key columns
- Live 7.2.3.19 instance via `ki_catalog.ki_datatypes`, `ki_catalog.ki_columns`,
  `ki_catalog.ki_functions`, `describe-table`, and the measured queries quoted above
