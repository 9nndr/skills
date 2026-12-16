---
parent-skill: migrations
purpose: core
layer: 2
load-when: Agent needs the mental model and key abstractions
---
<!-- generated: do not edit — source: knowledge/atoms/yii2/migrations/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Core guidance: Yii2 Database Migrations

## Name foreign keys and indexes deterministically

Give foreign keys and indexes explicit, stable names in `addForeignKey()`/`createIndex()` so `safeDown()` can drop them by the same name.

**Why:** Auto-generated constraint names differ per database, so an explicit name is required to reliably drop them on rollback.

## Keep each migration focused on one change

Scope each migration to a single logical schema change and use a descriptive generated name (`create_order_table`) rather than batching unrelated changes.

**Why:** Small focused migrations are easier to review, reorder, and roll back independently.

## Make every migration reversible

For each change in `safeUp()`, implement its inverse in `safeDown()`; if a change genuinely cannot be reversed, return `false` from `safeDown()` to state that explicitly.

**Why:** A reversible migration lets a bad deploy be rolled back, and an explicit false documents irreversibility instead of silently corrupting the down path.

## Use the schema builder for portable column types

Define columns with the schema builder (`$this->string()`, `$this->integer()->notNull()`) instead of raw SQL type strings so the migration works across database drivers.

**Why:** The schema builder emits driver-appropriate SQL, keeping migrations portable between MySQL, PostgreSQL, and others.
