---
parent-skill: d7-orm-queries
purpose: recipes
layer: 2
load-when: Agent follows a step-by-step procedure within the skill
---
<!-- generated: do not edit — source: knowledge/atoms/bitrix/d7-orm-queries/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Recipes: Bitrix D7 ORM Queries

## Recipe: Safe Getlist

1. Guard the query with `if (!\Bitrix\Main\Loader::includeModule('iblock')) { ... }`
before referencing the entity's DataManager.
   - Verify: The module is loaded, so `ElementTable` resolves without a class-not-found.
2. Call `EntityTable::getList` with an explicit `select`, an `order`, and a `filter`
whose keys are code literals and whose values hold the validated input.
   - Verify: The filter binds input as a parameter and selects only the named columns.
3. Iterate a large result with `while ($row = $result->fetch())`, or call
`$result->fetchAll()` for a small bounded set.
   - Verify: Rows are read once; memory stays flat for large sets.

## Recipe: Atomic Writes

1. Get the connection with `$conn = \Bitrix\Main\Application::getConnection();` and
call `$conn->startTransaction();` before the first write.
   - Verify: A transaction is open on the current connection.
2. Run the `add`/`update`/`delete` calls, checking `isSuccess()` on each Result and
throwing when one fails so control reaches the catch block.
   - Verify: A failed write raises before any commit runs.
3. Call `$conn->commitTransaction();` after the last successful write, and
`$conn->rollbackTransaction();` in the catch block on any failure.
   - Verify: A mid-sequence failure leaves the database in its pre-transaction state.
