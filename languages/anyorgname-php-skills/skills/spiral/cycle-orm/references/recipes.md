---
parent-skill: cycle-orm
purpose: recipes
layer: 2
load-when: Agent follows a step-by-step procedure within the skill
---
<!-- generated: do not edit — source: knowledge/atoms/spiral/cycle-orm/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Recipes: Spiral Cycle ORM

## Recipe: Entity And Repository

1. Declare `#[Entity(repository: UserRepository::class)]` on a `User` class with typed
`#[Column]` properties and an explicit primary key.
   - Verify: The schema compiler maps the entity to its table
2. In `UserRepository`, add `findActiveByEmail(string $email)` using
`$this->select()->where('email', $email)->where('active', true)->fetchOne()`.
   - Verify: The finder returns the matching entity or null, with the value bound
3. Modify the entity, then `$em->persist($user); $em->run();` to commit the change in a
single transactional unit of work.
   - Verify: The row is updated in the database after run() returns
