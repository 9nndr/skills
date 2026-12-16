---
parent-skill: orm-basics
purpose: core
layer: 2
load-when: Agent needs the mental model and key abstractions
---
<!-- generated: do not edit — source: knowledge/atoms/doctrine/orm-basics/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Core guidance: Doctrine ORM Basics

## Managed entities need no persist() to save changes

For an entity already loaded through the EntityManager (a managed entity),
mutate it and call `flush()` — do not call `persist()` again. Reserve
`persist()` for brand-new entities the unit of work has not seen.

**Why:** The unit of work automatically detects changes on managed entities via dirty
checking, so `persist()` on an update is redundant and can mask logic errors.

## remove() marks for deletion, flush() commits it

Delete an entity with `$em->remove($entity)` followed by `$em->flush()`. The
object stays in memory in the removed state until flush executes the DELETE, so
do not assume it is gone before flushing.

**Why:** Like inserts and updates, deletions are buffered in the unit of work; reading
the entity after `remove()` but before `flush()` still returns the old state.

## Read through repositories, write through the EntityManager

Query and load entities through a repository (`$em->getRepository(Order::class)`
or an injected custom repository) and reserve the EntityManager itself for
writes — `persist()`, `remove()`, and `flush()`.

**Why:** Separating read access (repositories) from write coordination (the
EntityManager) keeps query logic testable and the persistence surface small.
