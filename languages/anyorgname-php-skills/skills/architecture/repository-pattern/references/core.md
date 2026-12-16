---
parent-skill: repository-pattern
purpose: core
layer: 2
load-when: Agent needs the mental model and key abstractions
---
<!-- generated: do not edit — source: knowledge/atoms/architecture/repository-pattern/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Core guidance: Repository Pattern

## Name query intentions as methods

Encapsulate each meaningful query behind a named method (`findActiveByCustomer`) or a
specification, instead of letting callers assemble WHERE clauses.

**Why:** Named queries capture business intent, keep query logic in one place, and prevent duplicated
and divergent criteria scattered across the codebase.

## Keep one repository per aggregate root

Provide one repository per aggregate root and load or store the whole aggregate through it,
rather than a repository per table.

**Why:** Scoping repositories to aggregate roots keeps the aggregate's consistency boundary intact and
stops callers from persisting fragments that skip invariants.

## Return reconstituted domain objects

Have the repository return fully reconstituted domain objects (or null / a not-found result),
never raw rows, arrays, or ORM result sets.

**Why:** Callers should receive valid aggregates with their behavior, so the mapping from storage to
domain shape happens once, inside the repository.
