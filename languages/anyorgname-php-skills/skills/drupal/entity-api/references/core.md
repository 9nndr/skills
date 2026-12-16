---
parent-skill: entity-api
purpose: core
layer: 2
load-when: Agent needs the mental model and key abstractions
---
<!-- generated: do not edit — source: knowledge/atoms/drupal/entity-api/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Core guidance: Drupal Entity API

## Declare the entity type as a plugin with keys and handlers

Define the entity type via a `#[ContentEntityType]` attribute (or `@ContentEntityType` annotation) with `id`, `base_table`, `entity_keys`, and `handlers` for list builder, form, and access.

**Why:** Drupal discovers entity types as plugins; missing keys or handlers break generic UI, access, and storage.

## Declare base fields in baseFieldDefinitions()

Declare fields common to every bundle in `baseFieldDefinitions()` using `BaseFieldDefinition::create(...)`; reserve configurable fields for per-bundle needs added through the UI or config.

**Why:** Base fields are code-defined and always present, while configurable fields are site-builder additions per bundle.

## Set accessCheck explicitly on entity queries

On every entity query call `->accessCheck(TRUE)` for user-facing listings and `->accessCheck(FALSE)` only for deliberate system queries; never leave it unset.

**Why:** Since Drupal 10 the access check is mandatory, and an unchecked query can leak entities the current user may not view.

## Access entities through the entity type manager

Load and query entities via `$entityTypeManager->getStorage('my_entity')`, using an injected `EntityTypeManagerInterface`, not by writing SQL against the base table.

**Why:** Storage honors hooks, access control, translation, and cache invalidation that raw SQL bypasses.
