---
parent-skill: cache-layers
purpose: recipes
layer: 2
load-when: Agent follows a step-by-step procedure within the skill
---
<!-- generated: do not edit — source: knowledge/atoms/bitrix/cache-layers/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Recipes: Bitrix Cache Layers

## Recipe: Managed Cache Value

1. Get `$mc = \Bitrix\Main\Application::getInstance()->getManagedCache();` and try
`if ($mc->read($ttl, $key)) { $value = $mc->get($key); }`.
   - Verify: A warm cache returns the value from `get()` without recomputation.
2. On a miss, compute the DB-derived value, then `$mc->set($key, $value);` so the
kernel manages its lifetime.
   - Verify: The next request reads the value from cache instead of the DB.
3. Rely on the kernel's managed-cache clearing (admin "clear cache", option changes)
to invalidate the value, or call `$mc->clean($key)` explicitly when the source changes.
   - Verify: Clearing managed cache invalidates the value with no bespoke logic.

## Recipe: Tagged Cache List

1. Get `$cache = \Bitrix\Main\Data\Cache::createInstance();` and call
`$cache->initCache($ttl, $uniqueId, $initDir)`, building `$uniqueId` from all inputs.
   - Verify: A second call with the same inputs returns cached data via `getVars()`.
2. On a cache miss, open the tag cache with
`$tagged = \Bitrix\Main\Application::getInstance()->getTaggedCache();`,
call `$tagged->startTagCache($initDir)`, compute the data, then `registerTag('iblock_id_23')`.
   - Verify: The entry is associated with the iblock tag after `endTagCache()`.
3. Finish with `$tagged->endTagCache();` and `$cache->endDataCache($result);`, then in
the entity change handler call `$tagged->clearByTag('iblock_id_23')`.
   - Verify: Editing an element clears only the tagged entries; unrelated caches keep hits.
