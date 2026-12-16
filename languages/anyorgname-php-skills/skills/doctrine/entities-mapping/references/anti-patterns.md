---
parent-skill: entities-mapping
purpose: anti-patterns
layer: 1
load-when: Agent needs to avoid known bad patterns
---
<!-- generated: do not edit — source: knowledge/atoms/doctrine/entities-mapping/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Anti-patterns: Doctrine Entity Mapping

| Anti-pattern | Why it fails | Do instead |
| --- | --- | --- |
| New annotation-based mapping on ORM 3 | ORM 3 removed the annotation driver, so annotation mapping simply does not load and the entity is treated as unmapped. | Use native PHP attributes (or XML) for all new mapping, and convert legacy annotations during the ORM 3 upgrade. |
| Public mutable properties on the entity | Public setters everywhere let any caller push an entity into an invalid state, defeating the invariants the domain should enforce. | Keep mapped properties private and expose intent-revealing methods (for example `markPaid()`) that enforce valid transitions. |
| Running schema-tool update against production | The tool issues unversioned, potentially destructive ALTER and DROP statements with no review or rollback path. | Generate a reviewed migration with doctrine/migrations from the mapping diff and apply that, so schema changes are versioned and reversible. |
