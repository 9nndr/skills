---
parent-skill: entity-api
purpose: anti-patterns
layer: 1
load-when: Agent needs to avoid known bad patterns
---
<!-- generated: do not edit — source: knowledge/atoms/drupal/entity-api/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Anti-patterns: Drupal Entity API

| Anti-pattern | Why it fails | Do instead |
| --- | --- | --- |
| Using a content entity for deployable settings | Content entities are data in the database and are not exported by config sync, so the settings never travel between environments. | Model deployable settings as a config entity or simple configuration so config sync carries them. |
| Instantiating entities with new instead of storage | Directly instantiated entities miss default values, ids, and storage wiring, so saving them corrupts data. | Create entities via `$storage->create([...])` and persist with `->save()`. |
| Writing SQL against the entity base table | Raw SQL bypasses hooks, access control, translation, and cache invalidation, producing stale caches and security holes. | Use the entity query and storage APIs through the injected entity type manager instead. |
