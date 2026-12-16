---
parent-skill: orm
purpose: core
layer: 2
load-when: Agent needs the mental model and key abstractions
---
<!-- generated: do not edit — source: knowledge/atoms/cakephp/orm/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Core guidance: CakePHP ORM

## Guard mass assignment with _accessible and fieldList

Control which fields can be set from request data via the entity's `$_accessible`
map, and pass an explicit `fields`/`accessibleFields` option to `newEntity()` or
`patchEntity()` for sensitive columns.

**Why:** Marshalling request data straight onto an entity without an accessibility guard lets
an attacker set columns (like `is_admin`) that were never in the form.

## Encapsulate reusable query logic in custom finders

Put reusable query fragments in custom finder methods (`findActive`, `findPublished`)
on the Table and chain them with `find('active')`, instead of repeating `where()`
clauses across controllers.

**Why:** Finders keep query intent named and in one place, so business rules stay consistent
and are unit-testable at the Table level.

## Select only the columns you need for read-heavy queries

For list or report queries that do not need full entities, restrict columns with
`select([...])` and consider `->enableHydration(false)` to get plain arrays.

**Why:** Fetching every column and hydrating full entities is wasteful for large result sets;
selecting explicit columns cuts memory and hydration cost.
