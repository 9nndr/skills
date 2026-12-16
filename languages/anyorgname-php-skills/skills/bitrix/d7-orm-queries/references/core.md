---
parent-skill: d7-orm-queries
purpose: core
layer: 2
load-when: Agent needs the mental model and key abstractions
---
<!-- generated: do not edit — source: knowledge/atoms/bitrix/d7-orm-queries/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Core guidance: Bitrix D7 ORM Queries

## Always name the columns in select

Pass an explicit `select` listing only the fields you need, including any
reference sub-fields (`['ID', 'NAME', 'SECTION.NAME']`); do not rely on the
default select or fetch every column.

**Why:** A narrow select avoids loading unused columns and forces the reference joins you
actually need, keeping the generated SQL predictable.

## Iterate large result sets, materialise small ones

Loop with `while ($row = $result->fetch())` for large or streamed result sets;
call `$result->fetchAll()` only for small, bounded sets you need entirely in
memory at once.

**Why:** `fetch()` streams one row at a time with low memory, while `fetchAll()` loads
every row into an array and can exhaust memory on large tables.

## Declare stable joins as references, ad hoc ones as runtime

Model a relation you use repeatedly as a declared `Reference` field on the entity
map; express a one-off join inside a single query with a `runtime`
`ReferenceField` instead of adding permanent schema.

**Why:** Declared references keep common joins reusable and documented, while runtime
fields keep a rare join local to the one query that needs it.

## Wrap multi-write operations in a connection transaction

When several ORM writes must be atomic, get the connection with
`Application::getConnection()`, call `startTransaction()`, and commit on success
or `rollbackTransaction()` inside a catch on failure.

**Why:** Individual DataManager writes auto-commit; only an explicit transaction makes a
group of writes all-or-nothing.
