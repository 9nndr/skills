---
parent-skill: cache-layers
purpose: anti-patterns
layer: 1
load-when: Agent needs to avoid known bad patterns
---
<!-- generated: do not edit — source: knowledge/atoms/bitrix/cache-layers/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Anti-patterns: Bitrix Cache Layers

| Anti-pattern | Why it fails | Do instead |
| --- | --- | --- |
| Using the cache as primary storage | Caches are evicted and cleared routinely, so anything not recomputable is lost. | Keep the source of truth in the DB or a durable store and cache only a derived,<br>recomputable projection of it. |
| Caching per-user data under a shared key | One user's cached data then leaks to other users, a correctness and privacy bug. | Either exclude per-user data from the cache or include the user group/context in the<br>cache id so entries never cross users. |
| Clearing the whole cache to fix staleness | Flushing everything throws away valid caches and moves full load back onto the DB. | Register tags for the changed entity and clear by tag, so only the affected entries drop. |
