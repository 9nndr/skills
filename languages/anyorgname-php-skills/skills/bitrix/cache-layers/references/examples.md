---
parent-skill: cache-layers
purpose: examples
layer: 2
load-when: Agent needs a concrete, contrastive code example
---
<!-- generated: do not edit — source: knowledge/atoms/bitrix/cache-layers/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Canonical Example: Cache an iblock list with tag-based invalidation

_A catalog section list is expensive to build and must refresh when its iblock
elements change, not merely when a TTL expires._

## GOOD

```php version=8.2
use Bitrix\Main\Application;
use Bitrix\Main\Data\Cache;

$cache = Cache::createInstance();
$key = 'section_list_' . $iblockId . '_' . $sectionId;

if ($cache->initCache(3600, $key, '/catalog/lists')) {
    $items = $cache->getVars();
} elseif ($cache->startDataCache()) {
    $tagged = Application::getInstance()->getTaggedCache();
    $tagged->startTagCache('/catalog/lists');

    $items = load_section_elements($iblockId, $sectionId); // expensive
    if (empty($items)) {
        $cache->abortDataCache(); // never cache an empty result
    }

    $tagged->registerTag('iblock_id_' . $iblockId);
    $tagged->endTagCache();
    $cache->endDataCache($items);
}
// On element change: getTaggedCache()->clearByTag('iblock_id_' . $iblockId);
```

## Edge Cases

### Legacy code already using $CACHE_MANAGER

_When: You are patching existing legacy cache logic, not writing new code_

```php version=8.2
global $CACHE_MANAGER;
$CACHE_MANAGER->RegisterTag('iblock_id_' . $iblockId);
// keep the legacy facade; do not rewrite to D7 during an unrelated fix
```

## BAD

```php version=8.2
// TTL-only cache, no tag → serves stale data until the hour expires
$cache = \Bitrix\Main\Data\Cache::createInstance();
if ($cache->initCache(3600, 'section_list', '/catalog/lists')) {
    $items = $cache->getVars();
} elseif ($cache->startDataCache()) {
    $items = load_section_elements($iblockId, $sectionId);
    $cache->endDataCache($items); // no registerTag, empty result also cached
}
```

## WHY

The good path registers an iblock tag and aborts on an empty result, so a single
clearByTag invalidates exactly the affected entries and no failure is cached. The
bad path relies only on a TTL with no tag, so an editor's change is invisible until
the hour elapses, and an empty query result gets cached and served to everyone. The
legacy edge case shows keeping $CACHE_MANAGER when patching old code instead of
rewriting it.
