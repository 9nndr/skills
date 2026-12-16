---
parent-skill: migrations
purpose: recipes
layer: 2
load-when: Agent follows a step-by-step procedure within the skill
---
<!-- generated: do not edit — source: knowledge/atoms/yii2/migrations/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Recipes: Yii2 Database Migrations

## Recipe: Reversible Migration

1. Run `yii migrate/create create_order_table` to generate a timestamped migration class skeleton.
   - Verify: A new migration file appears in the migrations directory.
2. Build the table in `safeUp()` with the schema builder and drop it in `safeDown()` so the change is reversible.
   - Verify: safeDown() cleanly removes everything safeUp() created.
3. Run `yii migrate/up`, then confirm `yii migrate/down 1` reverts the change without errors.
   - Verify: The schema returns to its prior state after down.
