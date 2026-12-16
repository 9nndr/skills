---
parent-skill: entity-api
purpose: pitfalls
layer: 2
load-when: Agent hits a subtle bug or unexpected behavior
---
<!-- generated: do not edit — source: knowledge/atoms/drupal/entity-api/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Pitfalls: Drupal Entity API

## Config entity fails validation without a schema

A config entity throws schema errors or fails config export when its `config/schema/*.schema.yml` is missing.

**Why:** Drupal requires typed config schema to validate, translate, and export configuration entities.

**Fix:** Add a `config/schema/MODULE.schema.yml` describing every property of the config entity type.

## Entity query throws without accessCheck

An entity query without `accessCheck()` throws a QueryException on Drupal 10+.

**Why:** Drupal 10 made the access-check decision mandatory to prevent silent information disclosure.

**Fix:** Call `->accessCheck(TRUE)` or an explicit `->accessCheck(FALSE)` on every entity query.

## Adding a base field on an installed entity does nothing

Adding a new base field to an already-installed entity type has no effect until the schema is updated.

**Why:** Drupal installs entity schema once; later field additions need an explicit definition update.

**Fix:** Install the field in a `hook_update_N()` via `\Drupal::entityDefinitionUpdateManager()->installFieldStorageDefinition(...)`.
