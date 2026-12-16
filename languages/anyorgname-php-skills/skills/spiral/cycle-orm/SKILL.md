---
name: cycle-orm
description: >-
  Model persistence with Cycle ORM in Spiral — attribute-mapped entities, typed repositories,
  relations, and safe query building through the ORM. Use when the user wants to map a Spiral domain
  entity to a database table using Cycle ORM attributes; the user needs to declare has-one,
  has-many, or belongs-to relations between Cycle ORM entities; the user needs to load and query
  Cycle entities through a typed repository instead of raw SQL. Keywords: spiral, cycle-orm, orm,
  entities, repositories, relations, sql, database.
license: MIT
metadata:
  author: php-skills/maintainers
  skillSchemaVersion: 2
  version: 1.0.0
  tier: '1'
  pack: spiral
  status: stable
  maturity: stable
  trust:
    score: 1
    label: production-ready
    policy: activate-freely
  lifecycle: active
  review-by: '2027-06-01'
  php: '>=8.1'
  framework: spiral
  framework-min: '3.0'
  tags:
    - spiral
    - cycle-orm
    - orm
    - entities
    - repositories
    - relations
    - sql
    - database
    - reporting
    - migrations
    - ddl
    - persistence
  requires:
    - spiral/framework-structure
  related:
    - security/sql-injection-prevention
    - spiral/dependency-injection
  quality:
    score: 100
    display: 100 / 100
    computed-at: deterministic
---

<!-- generated: do not edit — source: knowledge/atoms/spiral/cycle-orm/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Spiral Cycle ORM

## When to use

- The user wants to map a Spiral domain entity to a database table using Cycle ORM attributes.
- The user needs to declare has-one, has-many, or belongs-to relations between Cycle ORM entities.
- The user needs to load and query Cycle entities through a typed repository instead of raw SQL.

## When NOT to use

- Do not force complex reporting or bulk analytical SQL through Cycle entities; use the query builder or a parameterized raw query.
- Do not use this skill to hand-write DDL; Cycle generates migrations from entity schema via the migrations component.

## Core guidance

- **Map entities with attributes and typed columns** — Annotate entities with `#[Entity]` and typed `#[Column(type: 'string')]` properties,
and declare the primary key explicitly rather than relying on implicit conventions.
- **Eager-load relations to avoid N+1 queries** — When you will read a relation for many parents, eager-load it with `->load('posts')`
on the select rather than accessing it lazily inside a loop.
- **Query through repositories with bound parameters** — Load entities through the repository's `select()->where('field', $value)` builder,
passing values as arguments so Cycle binds them, instead of composing raw SQL strings.

## Quick recipe

1. Declare `#[Entity(repository: UserRepository::class)]` on a `User` class with typed
`#[Column]` properties and an explicit primary key. (verify: The schema compiler maps the entity to its table)
2. In `UserRepository`, add `findActiveByEmail(string $email)` using
`$this->select()->where('email', $email)->where('active', true)->fetchOne()`. (verify: The finder returns the matching entity or null, with the value bound)
3. Modify the entity, then `$em->persist($user); $em->run();` to commit the change in a
single transactional unit of work. (verify: The row is updated in the database after run() returns)

## Best practices

- Bind a custom repository via `#[Entity(repository: UserRepository::class)]` and add
named finder methods there instead of repeating select builders across services
- Stage changes with `$em->persist($entity)` and commit them once with `$em->run()`,
grouping related writes into a single unit of work

## Anti-patterns

| Anti-pattern | Why it fails | Do instead |
| --- | --- | --- |
| Putting persistence methods on the entity | Cycle is a data-mapper ORM; persistence on the entity couples the domain model to the ORM and breaks the unit of work. | Persist through the entity manager (`$em->persist()`/`run()`) and keep entities as plain typed objects. |
| Loading all entities then filtering in PHP | Hydrating every row wastes memory and CPU and pushes work the database should do into the worker. | Filter with `select()->where(...)` and page with `->limit()`/`->offset()` so the database does the work. |
| Concatenating input into a Cycle query | Concatenated input is executed as SQL, reopening the injection hole the repository builder closes. | Pass values as `where('field', $value)` arguments so Cycle binds and escapes them. |

See [references/anti-patterns.md](references/anti-patterns.md).

## Common mistakes

1. **persist without run does not write** — Calling `persist()` without a following `run()` stages the change but never commits it. Fix: Always follow staged `persist()`/`delete()` calls with `$em->run()` to commit the unit of work.
2. **Lazy relation access in a loop is N+1** — Reading a lazy relation inside a loop over parents triggers one query per parent. Fix: Eager-load the relation with `->load('relation')` on the select before iterating.
3. **Identity map entities persist across worker requests** — A long-lived ORM/heap held across requests in a RoadRunner worker can serve stale entities. Fix: Use a request-scoped ORM/entity manager and clean the heap between requests.

## Version notes

- **Cycle ORM 2 uses PHP attributes for mapping** — Cycle ORM 2 (bundled with Spiral 3) maps entities with PHP 8 attributes, replacing the annotation classes used by Cycle 1.

## Security

- **Bind values in ORM queries at the boundary** — Treat any request-sourced filter value as untrusted: pass it as a `where('field', $value)`
argument so Cycle binds it, and never concatenate input into a `where()` expression or
raw DBAL query.

## Testing

- Activation and decision behavior are verified in `eval/scenarios/spiral/cycle-orm.yaml`.

## Additional resources

- [references/anti-patterns.md](references/anti-patterns.md)
- [references/core.md](references/core.md)
- [references/examples.md](references/examples.md)
- [references/pitfalls.md](references/pitfalls.md)
- [references/recipes.md](references/recipes.md)
- [references/version-differences.md](references/version-differences.md)

## Knowledge graph

**Prerequisites:** [spiral/framework-structure](../../spiral/framework-structure/SKILL.md)  
**Related:** [security/sql-injection-prevention](../../security/sql-injection-prevention/SKILL.md), [spiral/dependency-injection](../../spiral/dependency-injection/SKILL.md)  

<!-- graph-fragment: graph/fragments/spiral/cycle-orm.yaml -->
