---
parent-skill: migrations
purpose: pitfalls
layer: 2
load-when: Agent hits a subtle bug or unexpected behavior
---
<!-- generated: do not edit — source: knowledge/atoms/yii2/migrations/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Pitfalls: Yii2 Database Migrations

## Editing an already-applied migration

Changing a migration file after it has been applied in some environments causes schema drift between them.

**Why:** Yii2 records a migration as applied by name, so it never re-runs the edited body elsewhere, leaving environments inconsistent.

**Fix:** Never edit an applied migration; write a new migration for the additional change.

## Rollback fails because safeDown was not implemented

Running `yii migrate/down` errors or does nothing because `safeDown()` is empty or missing.

**Why:** Without an inverse, Yii2 cannot revert the change and the down command fails.

**Fix:** Implement the inverse operations in `safeDown()`, or return `false` to declare the migration irreversible.

## up() leaves a half-applied schema on failure

A migration using `up()` that fails midway leaves some statements applied and others not.

**Why:** `up()` is not wrapped in a transaction, so a mid-migration error strands the schema in a broken state.

**Fix:** Use `safeUp()`/`safeDown()` so the change runs transactionally and rolls back atomically on error.
