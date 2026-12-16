---
parent-skill: cache-layers
purpose: version-differences
layer: 3
load-when: Agent targets a specific PHP/framework version
---
<!-- generated: do not edit — source: knowledge/atoms/bitrix/cache-layers/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Version Differences: Bitrix Cache Layers

## Notes

- **Cache backend is configured in .settings.php** — On modern cores the cache backend (files, Memcached, Redis) is selected in
`.settings.php` under the `cache` service, so the same Data\Cache code runs on any
backend without changes.
- **D7 cache classes supersede the legacy facade** — The D7 `\Bitrix\Main\Data\Cache`, `ManagedCache`, and `TaggedCache` classes are
the current API; the global `$CACHE_MANAGER` remains as a legacy facade over the
same managed cache for older code.
