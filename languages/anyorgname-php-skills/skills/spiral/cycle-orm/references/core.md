---
parent-skill: cycle-orm
purpose: core
layer: 2
load-when: Agent needs the mental model and key abstractions
---
<!-- generated: do not edit — source: knowledge/atoms/spiral/cycle-orm/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Core guidance: Spiral Cycle ORM

## Put reusable queries on a custom repository

Bind a custom repository via `#[Entity(repository: UserRepository::class)]` and add
named finder methods there instead of repeating select builders across services.

**Why:** A custom repository centralizes query intent behind named methods, so callers depend
on domain finders rather than duplicating query logic.

## Persist through the entity manager transaction

Stage changes with `$em->persist($entity)` and commit them once with `$em->run()`,
grouping related writes into a single unit of work.

**Why:** Cycle batches persistence in a transactional unit of work; running once keeps related
inserts and updates atomic and cuts round trips.
