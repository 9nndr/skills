---
parent-skill: query-builder
purpose: core
layer: 2
load-when: Agent needs the mental model and key abstractions
---
<!-- generated: do not edit — source: knowledge/atoms/codeigniter/query-builder/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Core guidance: CodeIgniter 4 Query Builder

## Understand when the builder state resets

Know that terminal calls like `get()` reset the builder, while `getCompiledSelect()`
keeps state; start a fresh `$db->table('t')` per logical query to avoid leaked clauses.

**Why:** Reusing a builder instance across queries can carry over `where()` clauses and
produce wrong results that are hard to trace.

## Choose the result method that matches the consumer

Use `getResult()` for objects, `getResultArray()` for arrays, and `getRow()` /
`getRowArray()` for a single row; call `getResult(Entity::class)` to hydrate entities.

**Why:** Picking the right result method avoids ad-hoc casting and keeps the consumer's
expected shape explicit at the call site.

## Select only the columns you need for performance

Name the columns in `select('id, name')` instead of relying on `SELECT *`, and add
`limit()` when the caller only needs a page of rows.

**Why:** Narrow projections and explicit limits cut row width and memory, keeping large-table
queries within the request's performance budget.
