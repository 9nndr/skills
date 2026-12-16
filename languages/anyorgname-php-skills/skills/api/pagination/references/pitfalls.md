---
parent-skill: pagination
purpose: pitfalls
layer: 2
load-when: Agent hits a subtle bug or unexpected behavior
---
<!-- generated: do not edit — source: knowledge/atoms/api/pagination/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Pitfalls: API Pagination

## Deep offsets get progressively slower

A query like `LIMIT 20 OFFSET 100000` still scans and discards the first 100000 rows before returning the page.

**Why:** The database materializes and throws away every skipped row, so page latency grows linearly with page depth.

**Fix:** Switch deep pagination to keyset/cursor so each page seeks directly to the next range via an index.

## Offset pagination skips or repeats rows under writes

With offset/limit, a row inserted or deleted between page requests shifts the window, so clients skip or see duplicate items.

**Why:** OFFSET counts from the start each time, so any change before the current offset moves every later row by one.

**Fix:** Use cursor (keyset) pagination anchored on a stable key so the next page continues from the last seen item regardless of inserts.

## Honoring an unbounded client page size

Trusting the client's `per_page` without a cap lets `?per_page=1000000` pull the whole table in one response.

**Why:** An uncapped page size defeats pagination and hands clients a trivial resource-exhaustion lever.

**Fix:** Clamp the requested size to a hard maximum server-side and document the ceiling.
