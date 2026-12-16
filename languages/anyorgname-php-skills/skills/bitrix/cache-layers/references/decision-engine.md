---
parent-skill: cache-layers
purpose: decision-engine
layer: 1
load-when: Agent must choose between implementation approaches
---
<!-- generated: do not edit — source: knowledge/atoms/bitrix/cache-layers/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Decision Engine: Bitrix Cache Layers

> Walk this engine before choosing an implementation path.

## Decision Tree

```text
What are you caching — rendered component HTML, or PHP data/query results?

├── PHP data / query: Must the entry clear automatically when a specific entity or iblock changes?

│   ├── TTL / kernel-managed clear: → managed — use ManagedCache for DB-derived kernel-cleared data, or Data\Cache with a TTL for simple recomputable values.

│   └── Needs entity-driven clear: → tagged — wrap Data\Cache with TaggedCache (startTagCache/registerTag) and clear by tag on entity change.

└── Rendered HTML: → autocache — cache the component output via component cache time and cache keys, and register tags for auto-clear.

```

## Priority Matrix

| Rank | Option | Choose when | Avoid when |
| --- | --- | --- | --- |
| 1 | TaggedCache (tag-based invalidation) | Cached data depends on iblock elements or ORM entities that change independently of a TTL. | Data is static or cheap to recompute, where a simple TTL cache is enough and tagging adds overhead. |
| 2 | ManagedCache (kernel-managed) | Values derive from the DB and should drop whenever the kernel clears managed cache (options, structure). | You need entity-precise clearing (use TaggedCache) or you are caching rendered HTML (use autocache). |
| 3 | Component autocache (HTML) | You are caching the rendered output of a component and want template-level caching with tags. | You need a raw PHP value or query result rather than HTML; use Data\Cache or TaggedCache instead. |

## Decision Table

| Condition | Action | Verify |
| --- | --- | --- |
| You want to cache the rendered HTML of a component (menu, catalog section, banner). | autocache — set the component cache time and cache keys, and register tags so edits clear the HTML. | Repeated requests serve cached HTML and an element edit clears the component cache. |
| You are fixing existing legacy cache code that already uses the global $CACHE_MANAGER. | legacy — keep $CACHE_MANAGER and make a minimal local fix; introduce D7 Data\Cache only in new code paths. | The legacy cache facade is unchanged and the fix stays confined to the buggy lines. |
| A value is derived from the DB and must drop when the kernel clears managed cache. | managed — store it with ManagedCache so it participates in the kernel cache-clearing lifecycle. | Clearing managed cache from the admin panel invalidates the value without custom code. |
| A value is cheap to recompute and tolerates being a little stale for a fixed window. | managed — use Data\Cache with an explicit TTL and a key derived from all inputs. | The value refreshes after the TTL and the key changes when any input changes. |
| A cached list or query depends on iblock elements that editors change independently. | tagged — wrap the cache in TaggedCache, registerTag for the iblock, and clearByTag on element change. | Editing one element clears only the tagged entries, and unrelated caches keep their hits. |
