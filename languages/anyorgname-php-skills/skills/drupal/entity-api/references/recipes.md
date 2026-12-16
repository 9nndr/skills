---
parent-skill: entity-api
purpose: recipes
layer: 2
load-when: Agent follows a step-by-step procedure within the skill
---
<!-- generated: do not edit — source: knowledge/atoms/drupal/entity-api/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Recipes: Drupal Entity API

## Recipe: Define Content Entity

1. Create the entity class under `src/Entity/` extending `ContentEntityBase` with a `#[ContentEntityType]` attribute defining id, base_table, entity_keys, and handlers.
   - Verify: The entity type appears in `drush entity:types`.
2. Implement `baseFieldDefinitions()` returning each field via `BaseFieldDefinition::create(...)`, then install the entity schema.
   - Verify: The base table and its columns exist after install.
3. Use `$storage->create([...])->save()` to write and `$storage->getQuery()->accessCheck(TRUE)->execute()` to read.
   - Verify: Created entities are found by the access-checked query.
