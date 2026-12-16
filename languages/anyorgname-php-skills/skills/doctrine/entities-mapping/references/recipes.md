---
parent-skill: entities-mapping
purpose: recipes
layer: 2
load-when: Agent follows a step-by-step procedure within the skill
---
<!-- generated: do not edit — source: knowledge/atoms/doctrine/entities-mapping/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Recipes: Doctrine Entity Mapping

## Recipe: Map Entity

1. Add `#[ORM\Entity]` (and `#[ORM\Table(name: 'orders')]` if the table name
differs) to the class so Doctrine treats it as a mapped entity.
   - Verify: `orm:mapping:describe App\Entity\Order` lists the class without a mapping error.
2. Add an id property with `#[ORM\Id]`, `#[ORM\GeneratedValue]`, and
`#[ORM\Column]` so the entity has a primary key and a generation strategy.
   - Verify: The mapping describe output shows the id field flagged as the identifier.
3. Map each field with `#[ORM\Column(type: ..., nullable: ...)]`, then generate a
reviewed migration from the mapping diff and apply it.
   - Verify: The generated migration creates the table with the expected columns, types, and nullability.
