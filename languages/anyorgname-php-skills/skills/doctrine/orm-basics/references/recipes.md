---
parent-skill: orm-basics
purpose: recipes
layer: 2
load-when: Agent follows a step-by-step procedure within the skill
---
<!-- generated: do not edit — source: knowledge/atoms/doctrine/orm-basics/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Recipes: Doctrine ORM Basics

## Recipe: Persist New Entity

1. Instantiate the entity with its required constructor data, then call
`$em->persist($order)` to schedule it for insertion.
   - Verify: The entity is in the managed state and appearing in the pending inserts of the unit of work.
2. Call `$em->flush()` once at the end of the use case so Doctrine runs the INSERT
inside a single transaction and populates the generated identifier.
   - Verify: `$order->getId()` is non-null after flush and the row exists in the table.
3. Fetch the entity back with `$em->getRepository(Order::class)->find($id)` in a
fresh unit of work (or after `clear()`) to confirm it round-trips from the database.
   - Verify: The reloaded entity matches the persisted data and is a distinct managed instance.
