---
name: eloquent-relationships
description: >-
  Model associations between Eloquent models — hasOne, hasMany, belongsTo, belongsToMany,
  hasManyThrough, and polymorphic relations — and load them efficiently with eager loading to avoid
  N+1 queries. Use when the user has slow pages or a flood of queries from accessing a relationship
  inside a loop and needs to eager load with `with()`, `load()`, or `loadMissing()`; the user needs
  a many-to-many association through a pivot table — users and roles, posts and tags — with
  `belongsToMany` and optional pivot columns; the user needs to relate two Eloquent models — a user
  has many posts, a post belongs to a user, an order has one invoice; the user needs one model
  (comments, images) to belong to several parent types and reaches for `morphTo`/`morphMany`
  polymorphic relations. Keywords: eloquent, relationships, orm, eager-loading, n+1, performance,
  sql, laravel.
license: MIT
metadata:
  author: php-skills/maintainers
  skillSchemaVersion: 2
  version: 1.0.0
  tier: '2'
  pack: laravel
  status: stable
  maturity: stable
  trust:
    score: 1
    label: production-ready
    policy: activate-freely
  lifecycle: active
  review-by: '2027-06-01'
  php: '>=8.1'
  framework: laravel
  framework-min: '10.0'
  framework-max: 12.x
  tags:
    - eloquent
    - relationships
    - orm
    - eager-loading
    - n+1
    - performance
    - sql
    - laravel
    - aggregate
    - accessor
    - mass-assignment
    - security
  related:
    - audit/laravel
    - doctrine/associations
    - doctrine/orm-basics
    - laravel/eloquent-casting
    - laravel/queues
    - security/sql-injection-prevention
  behavior:
    - ai-rules/strategy-minimal-diff
  quality:
    score: 100
    display: 100 / 100
    computed-at: deterministic
  contract:
    contractVersion: 1
    inputs: 1
    outputs: 1
    confidence: 0.95
    risk: low
    produces:
      - orm.relationships-defined
    requires:
      - orm.models-present
---

<!-- generated: do not edit — source: knowledge/atoms/laravel/eloquent-relationships/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Eloquent Relationships

## When to use

- The user has slow pages or a flood of queries from accessing a relationship
inside a loop and needs to eager load with `with()`, `load()`, or `loadMissing()`.
- The user needs a many-to-many association through a pivot table — users and
roles, posts and tags — with `belongsToMany` and optional pivot columns.
- The user needs to relate two Eloquent models — a user has many posts, a post
belongs to a user, an order has one invoice.
- The user needs one model (comments, images) to belong to several parent types
and reaches for `morphTo`/`morphMany` polymorphic relations.

## When NOT to use

- Do not use this skill when the project uses the query builder, Doctrine, or a
non-Laravel stack without Eloquent models.
- Do not hydrate Eloquent relationships for large analytical aggregates; use a raw
query builder join or a database view instead.

## Core guidance

- **Choose the relationship type by cardinality and foreign-key ownership** — Pick the relationship by where the foreign key lives and how many rows relate:
one-to-one uses `hasOne`/`belongsTo`, one-to-many uses `hasMany`/`belongsTo`,
and many-to-many uses `belongsToMany` over a pivot table.
- **Eager load relationships accessed in a loop to kill N+1** — When a relationship is read inside a loop, eager load it up front with
`Model::with('relation')` on a fresh query or `$collection->load('relation')`
on an already-loaded collection, turning N+1 queries into two.

## Decision Engine

> Walk this section before choosing an implementation path.

```text
How many rows relate, and does one model own many types of parent?

├── Many-to-many: → belongsToMany on both models over a pivot table, using attach/detach/sync to
manage links and withPivot for extra columns.

├── One-to-many: → hasMany on the parent and belongsTo on the child (user hasMany posts; post
belongsTo user).

├── One-to-one: → hasOne on the parent, belongsTo on the child that owns the foreign key (user
hasOne profile; profile belongsTo user).

└── Polymorphic: → morphMany on each parent and morphTo on the child (post morphMany comments,
video morphMany comments, comment morphTo commentable).

```

**Full engine:** [references/decision-engine.md](references/decision-engine.md) — Decision Tree, Priority Matrix, Decision Table.

## Workflows

### Workflow: Define One To Many

```text
Progress:
- [ ] Add the foreign key to the child table in a migration —
`$table->foreignId('user_id')->constrained()->cascadeOnDelete();`
- [ ] Declare `hasMany(Post::class)` on the parent and `belongsTo(User::class)` on the
child model
- [ ] In the controller or query, eager load the relation with `User::with('posts')->get()`
wherever it is read in a loop
```

1. Add the foreign key to the child table in a migration —
`$table->foreignId('user_id')->constrained()->cascadeOnDelete();`.
   - Verify: The migration runs and the `posts.user_id` column with its index exists.
2. Declare `hasMany(Post::class)` on the parent and `belongsTo(User::class)` on the
child model.
   - Verify: `$user->posts` returns a Collection and `$post->user` returns the owning User.
3. In the controller or query, eager load the relation with `User::with('posts')->get()`
wherever it is read in a loop.
   - Verify: The endpoint runs a constant number of queries regardless of user count.

### Workflow: Define Many To Many

```text
Progress:
- [ ] Create a pivot migration named for both models in singular alphabetical order
(`role_user`) with both foreign keys and any extra pivot columns
- [ ] Declare `belongsToMany(Role::class)->withPivot('expires_at')->withTimestamps()`
on User and the mirror relation on Role
- [ ] Manage the links with `$user->roles()->sync($ids)` to replace the full set or
`attach($id, ['expires_at' => $when])` to add one with pivot data
```

1. Create a pivot migration named for both models in singular alphabetical order
(`role_user`) with both foreign keys and any extra pivot columns.
   - Verify: The `role_user` table exists with `role_id` and `user_id` foreign keys.
2. Declare `belongsToMany(Role::class)->withPivot('expires_at')->withTimestamps()`
on User and the mirror relation on Role.
   - Verify: `$user->roles` returns the linked roles with pivot data accessible.
3. Manage the links with `$user->roles()->sync($ids)` to replace the full set or
`attach($id, ['expires_at' => $when])` to add one with pivot data.
   - Verify: After sync, `$user->roles()->pluck('id')` matches the intended id set.

## Best practices

- Constrain eager loads with a closure — `with(['posts' => fn ($q) => $q->where('published', true)->select(['id', 'user_id', 'title'])])` —
to load only the rows and columns you actually render
- Use `hasManyThrough` to reach a distant relation via an intermediate model —
a country has many posts through users — instead of loading the middle model
and looping
- Call `loadMissing('relation')` instead of `load('relation')` when a caller may
have already eager loaded the relation, so it is fetched at most once
- Call `Model::preventLazyLoading(! app()->isProduction())` in a service provider
so any un-eager-loaded relationship access throws during development and tests

## Anti-patterns

| Anti-pattern | Why it fails | Do instead |
| --- | --- | --- |
| Querying relationships inside an accessor | Every serialization or Blade render of the model fires the accessor's query,<br>reintroducing N+1 through the back door. | Eager load with withSum()/withCount() or compute the value from an already-loaded<br>relation instead of querying inside the accessor. |
| Mass-assigning request input into related models | An empty guard with raw request input lets an attacker set any column —<br>including foreign keys or role flags — through relationship writes. | Declare an explicit `$fillable` allow-list and pass only validated, named<br>attributes to relationship create/update methods. |
| Relying on lazy loading inside a loop | Lazy access in a loop is the direct cause of N+1; it degrades quietly until the<br>table grows and the endpoint times out. | Eager load the relation with with()/load() and enable preventLazyLoading in<br>development so the pattern cannot slip through. |

See [references/anti-patterns.md](references/anti-patterns.md).

## Debugging

1. **Counting related rows in PHP loads the whole relation** — Loading the full relation to count wastes memory and a query when the database
can return the count directly. Fix: Use `withCount('comments')` on the parent query and read `$post->comments_count`,
or `$post->comments()->count()` for a single aggregate query.
2. **N+1 queries from lazy loading in a loop** — Each lazy access is a separate query, so a page listing 100 posts runs 101
queries and scales linearly with row count. Fix: Eager load up front — `Post::with('author')->get()` — or `$posts->load('author')`
on an already-loaded collection, collapsing it to two queries.
3. **Confusing the relationship property with the method** — Dynamic property access executes and caches the relation, but the method form
returns an unexecuted builder for further constraints. Fix: Use the method form (`$user->posts()->where(...)`) to add constraints and the
property form (`$user->posts`) to read the already-loaded results.
4. **Non-conventional foreign keys silently break relations** — Eloquent infers key names by convention; a column like `author_uuid` is not
detected, so the relation quietly returns nothing. Fix: Pass the keys explicitly — `belongsTo(User::class, 'author_uuid', 'uuid')` — so
Eloquent joins on the real columns.

## Performance notes

- **Counting related rows in PHP loads the whole relation** — Calling `count($post->comments)` or `$post->comments->count()` hydrates every
related row just to get a number.
- **N+1 queries from lazy loading in a loop** — Accessing `$post->author` inside a `foreach ($posts as $post)` loop issues one
extra query per post — the classic N+1 problem.
- **Constrain and select columns on eager loads** — Constrain eager loads with a closure — `with(['posts' => fn ($q) => $q->where('published', true)->select(['id', 'user_id', 'title'])])` —
to load only the rows and columns you actually render.
- **Eager load relationships accessed in a loop to kill N+1** — When a relationship is read inside a loop, eager load it up front with
`Model::with('relation')` on a fresh query or `$collection->load('relation')`
on an already-loaded collection, turning N+1 queries into two.
- **Enable preventLazyLoading in non-production to catch N+1 early** — Call `Model::preventLazyLoading(! app()->isProduction())` in a service provider
so any un-eager-loaded relationship access throws during development and tests.

## Production checklist

- [ ] Confirm every relationship read inside a loop or Blade `@foreach` is eager
loaded with with()/load() before shipping.
- [ ] Confirm every model written through a relationship declares an explicit
`$fillable` allow-list and never uses `$guarded = []` with raw request input.
- [ ] Confirm each relation's foreign-key column exists, is indexed, and matches the
key names passed to the relationship method.
- [ ] Confirm belongsToMany relations declare withPivot() for extra columns and
withTimestamps() when the pivot has created_at/updated_at.
- [ ] Confirm `Model::preventLazyLoading()` is enabled in local and test environments
so N+1 regressions fail fast.
- [ ] Confirm hot-path eager loads constrain rows and select only the columns the
response actually uses, including the foreign key.

## Version notes

- **Relationship method return types tightened in Laravel 11+** — From Laravel 11, relationship methods carry generic return-type hints
(e.g. `HasMany<Post>`), improving static analysis and IDE completion.
- **preventLazyLoading available from Laravel 8.43** — `Model::preventLazyLoading()` and strict-loading exceptions are available from
Laravel 8.43+, so every supported 10.x–12.x release includes them.
- **Laravel 13 prevents lazy loading by default outside production** — Laravel 13 enables `Model::preventLazyLoading()` in non-production by
default; eager-load relationships to avoid `LazyLoadingViolationException`.

## Security

- **Guard relationship writes against mass assignment** — Never pass raw request input straight into relationship create/update calls;
declare an explicit `$fillable` allow-list on each related model and pass only
validated attributes so foreign keys and privileged columns cannot be spoofed.
- **Scope relationship queries to the authorized owner** — Load user-owned data through the owner relationship
(`$request->user()->posts()->findOrFail($id)`) rather than querying the model
globally, so one user cannot read or mutate another user's rows.

## Testing

- Activation and decision behavior are verified in `eval/scenarios/laravel/eloquent-relationships.yaml`.

## Additional resources

- [references/anti-patterns.md](references/anti-patterns.md)
- [references/core.md](references/core.md)
- [references/decision-engine.md](references/decision-engine.md)
- [references/examples.md](references/examples.md)
- [references/pitfalls.md](references/pitfalls.md)
- [references/recipes.md](references/recipes.md)
- [references/security.md](references/security.md)
- [references/version-differences.md](references/version-differences.md)

## Knowledge graph

**Related:** [audit/laravel](../../audit/laravel/SKILL.md), [doctrine/associations](../../doctrine/associations/SKILL.md), [doctrine/orm-basics](../../doctrine/orm-basics/SKILL.md), [laravel/eloquent-casting](../../laravel/eloquent-casting/SKILL.md), [laravel/queues](../../laravel/queues/SKILL.md), [security/sql-injection-prevention](../../security/sql-injection-prevention/SKILL.md)  
**Behavior constraints:** [ai-rules/strategy-minimal-diff](../../ai-rules/strategy-minimal-diff/SKILL.md)  

<!-- graph-fragment: graph/fragments/laravel/eloquent-relationships.yaml -->

## Skill contract

**Produces:** `orm.relationships-defined`  
**Requires:** `orm.models-present`  
**Risk:** low · **Confidence:** 0.95

<!-- contract-fragment: contracts/fragments/laravel/eloquent-relationships.yaml -->
