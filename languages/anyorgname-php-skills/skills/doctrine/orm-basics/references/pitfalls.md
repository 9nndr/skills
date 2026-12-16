---
parent-skill: orm-basics
purpose: pitfalls
layer: 2
load-when: Agent hits a subtle bug or unexpected behavior
---
<!-- generated: do not edit — source: knowledge/atoms/doctrine/orm-basics/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Pitfalls: Doctrine ORM Basics

## Using a detached entity after clear() silently no-ops

After `$em->clear()` (or across a serialized boundary) an entity becomes detached, so mutating it and flushing writes nothing.

**Why:** A detached entity is no longer tracked by the unit of work, so dirty checking ignores it and the update is lost.

**Fix:** Re-fetch the entity by id, or merge it back with `$em->find(Entity::class, $id)` before mutating, so it is managed again.

## Flushing inside a tight loop issues one transaction per row

Calling `flush()` on every iteration of a large loop runs a separate transaction and changeset computation per row.

**Why:** Each flush commits a transaction and re-computes changesets for all managed entities, turning an O(n) insert into O(n^2) work.

**Fix:** Batch the writes — flush once at the end, or every N rows paired with `clear()`, so one transaction covers many entities.

## Changes lost because flush() was never called

Calling `persist()` or mutating a managed entity without a later `flush()` silently discards the change.

**Why:** The unit of work only synchronizes to the database on flush; without it the request ends and nothing is written.

**Fix:** Ensure a single `flush()` runs at the end of the use case (often in a service or a request middleware), and assert persistence in a test.
