---
parent-skill: query-builder
purpose: pitfalls
layer: 2
load-when: Agent hits a subtle bug or unexpected behavior
---
<!-- generated: do not edit — source: knowledge/atoms/codeigniter/query-builder/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Pitfalls: CodeIgniter 4 Query Builder

## getRow returns null on no match

`getRow()` returns `null` when no row matches, not an empty object.

**Why:** Code that immediately reads `$row->id` throws on a null result for a missing record.

**Fix:** Check the result for `null` and return a 404 or domain error before dereferencing.

## Querying inside a loop causes N+1 round trips

Running a builder query for each row of a parent result issues one query per iteration.

**Why:** N+1 queries multiply latency and DB load and are the most common CodeIgniter performance regression.

**Fix:** Fetch related rows in one query with `whereIn()` or a join, then group in PHP.

## Concatenating input into a where string

Passing a fully-built string like `where("email = '$email'")` skips escaping.

**Why:** The value is inlined verbatim, so a crafted email string injects arbitrary SQL.

**Fix:** Use `where('email', $email)` so the builder binds and escapes the value.
