---
parent-skill: strategy-bitrix-d7-incremental
purpose: pitfalls
layer: 2
load-when: Agent hits a subtle bug or unexpected behavior
---
<!-- generated: do not edit — source: knowledge/atoms/ai-rules/strategy-bitrix-d7-incremental/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Pitfalls: Strategy — Incremental Bitrix D7 Migration

## Legacy and D7 writing the same data inconsistently

During coexistence, a legacy path and a D7 path writing the same records can drift
if they apply different rules or caches.

**Why:** Two writers with different assumptions produce inconsistent data and cache states
that are hard to diagnose after the fact.

**Fix:** Route all writes for a migrated entity through a single path and treat the other as
read-only until the cutover is complete.

## Editing Bitrix core files that updates overwrite

Modifying files under the Bitrix core during a migration means the next platform
update silently reverts the changes.

**Why:** Core files are replaced on update, so the migration work vanishes and the portal
reverts to legacy behavior without warning.

**Fix:** Put migration logic in your own module or in D7 event handlers, and never edit
core files in place.

## Forgetting to include the module before D7 calls

Calling a D7 ORM entity without first including its module leaves the class
unavailable and fails at runtime.

**Why:** Bitrix loads module classes on demand, so a D7 call before the module is included
throws a class-not-found error in production.

**Fix:** Include the required module through the loader before using its D7 classes, and
handle the case where inclusion fails.
