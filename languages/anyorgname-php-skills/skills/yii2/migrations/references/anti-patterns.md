---
parent-skill: migrations
purpose: anti-patterns
layer: 1
load-when: Agent needs to avoid known bad patterns
---
<!-- generated: do not edit — source: knowledge/atoms/yii2/migrations/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Anti-patterns: Yii2 Database Migrations

| Anti-pattern | Why it fails | Do instead |
| --- | --- | --- |
| Bundling unrelated schema changes in one migration | A monolithic migration cannot be rolled back partially and is hard to review or cherry-pick. | Split each logical change into its own focused, independently reversible migration. |
| Calling Active Record models inside migrations | Models evolve over time, so an old migration that references a later model shape breaks when re-run on a fresh database. | Manipulate data with direct `$this->update()`/`$this->insert()` schema commands that stay stable over time. |
| Hard-coding driver-specific SQL DDL | Driver-specific SQL breaks the moment the migration runs against a different database engine. | Use the portable schema builder methods and pass engine options through table options instead. |
