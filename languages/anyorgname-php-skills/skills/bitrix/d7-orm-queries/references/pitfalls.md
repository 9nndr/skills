---
parent-skill: d7-orm-queries
purpose: pitfalls
layer: 2
load-when: Agent hits a subtle bug or unexpected behavior
---
<!-- generated: do not edit — source: knowledge/atoms/bitrix/d7-orm-queries/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Pitfalls: Bitrix D7 ORM Queries

## Stale reads from the ORM entity cache after a direct write

When an entity has ORM caching enabled and rows change through a path that
bypasses its DataManager, a later `getList` can return stale cached rows.

**Why:** The ORM caches results and only invalidates them on writes through its own DataManager.

**Fix:** Route writes through the entity's DataManager so its cache is cleared, or clean
the entity's managed cache explicitly after an out-of-band change.

## fetchAll on an unbounded result exhausts memory

Calling `fetchAll()` on a query with no `limit` loads every matching row into an
array and can exhaust PHP memory on a large table.

**Why:** fetchAll materialises the whole result set at once instead of streaming it.

**Fix:** Iterate with `while ($row = $result->fetch())` for large sets, and always bound
paged queries with `limit`/`offset`.

## N+1 queries by fetching relations in a loop

Fetching a list and then calling a second getList per row to load its related
entity issues one query per row (N+1) and dominates response time.

**Why:** Each loop iteration round-trips to the database instead of joining once.

**Fix:** Select the related columns through a Reference or runtime ReferenceField in the
original getList so the relation loads in a single joined query.
