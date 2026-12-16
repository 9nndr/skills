---
name: active-record
description: >-
  Model database tables with Yii2 Active Record — define models, declare relations, and build safe
  parameterized queries that avoid SQL injection. Use when the user wants to define a Yii2 Active
  Record model class mapped to a database table; the user is building a Yii2 query with the query
  builder or Active Record find to filter records from user input; the user needs to declare a Yii2
  Active Record relation with hasOne or hasMany between models. Keywords: yii2, active-record, orm,
  relations, query, sql, input, php74.
license: MIT
metadata:
  author: php-skills/maintainers
  skillSchemaVersion: 2
  version: 1.0.0
  tier: '1'
  pack: yii2
  status: stable
  maturity: stable
  trust:
    score: 1
    label: production-ready
    policy: activate-freely
  lifecycle: active
  review-by: '2027-06-01'
  php: '>=7.4'
  framework: yii2
  framework-min: '2.0'
  tags:
    - yii2
    - active-record
    - orm
    - relations
    - query
    - sql
    - input
    - php74
    - nosql
    - reporting
    - injection
    - security
  requires:
    - yii2/structure-basics
  quality:
    score: 100
    display: 100 / 100
    computed-at: deterministic
---

<!-- generated: do not edit — source: knowledge/atoms/yii2/active-record/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Yii2 Active Record

## When to use

- The user wants to define a Yii2 Active Record model class mapped to a database table.
- The user is building a Yii2 query with the query builder or Active Record find to filter records from user input.
- The user needs to declare a Yii2 Active Record relation with hasOne or hasMany between models.

## When NOT to use

- Do not use SQL Active Record for MongoDB, Redis, or Elasticsearch data; use the dedicated Yii2 extension for that store.
- Do not force complex analytical or reporting SQL through Active Record models when the Query Builder or a raw parameterized query is clearer.

## Core guidance

- **Bind user input as parameters, never concatenate** — Pass user input as bound parameters — `->where(['status' => $input])` or `->where('name = :n', [':n' => $input])` — and never build the condition string by concatenating the value.

## Quick recipe

1. Create a class extending `yii\db\ActiveRecord`, implement `tableName()`, and declare validation in `rules()`. (verify: `Model::find()->one()` returns a populated model.)
2. Add a `getOrders()` method returning `$this->hasMany(Order::class, ['user_id' => 'id'])`. (verify: `$user->orders` returns the related records.)
3. Filter by bound input and eager-load: `User::find()->where(['status' => $input])->with('orders')->all()`. (verify: The query runs a constant number of statements and rejects hostile input safely.)

## Best practices

- Add `->asArray()` to queries that only read data for display, so Yii2 returns plain arrays instead of hydrating full model objects
- When iterating models and touching a relation, eager-load it with `->with('relation')` instead of accessing the relation inside the loop
- Define each relation as a `getOrders()` method returning `$this->hasMany(Order::class, ['user_id' => 'id'])`, then access it as the `$model->orders` property
- Declare validation in the model `rules()` and rely on `->validate()` (called by `->save()`) instead of validating ad hoc; use scenarios when different contexts need different rules

## Anti-patterns

| Anti-pattern | Why it fails | Do instead |
| --- | --- | --- |
| Concatenating input into the where condition | String interpolation puts untrusted data into the SQL, opening a direct SQL injection vulnerability. | Use the hash condition `['name' => $name]` or a named placeholder with a bound parameter. |
| Skipping validation with save(false) | Bypassing validation lets malformed or hostile data reach the database, defeating the model rules. | Only use `save(false)` for trusted internal writes; validate untrusted input by letting `save()` run the rules. |
| Querying relations inside the render loop | Per-row relation access reintroduces the N+1 query storm that eager loading exists to prevent. | Eager-load every relation the view touches with `->with(...)` before the loop. |

See [references/anti-patterns.md](references/anti-patterns.md).

## Common mistakes

1. **Unsafe attributes are silently dropped on load()** — Calling `$model->load($_POST)` only sets attributes marked safe in `rules()`; attributes without a validation rule are silently ignored. Fix: Add a validation rule (or the `safe` validator) for every attribute that should accept mass-assigned input.
2. **Accessing a relation in a loop causes N+1 queries** — Reading `$model->relation` inside a `foreach` runs a separate query for every iteration. Fix: Eager-load the relation up front with `->with('relation')` before iterating.
3. **save() returning false without checking errors** — A record silently fails to persist because `save()` returned false on a validation error that was never checked. Fix: Check the boolean result of `save()` and read `$model->errors` to surface the validation failure.

## Version notes

- **Active Record class references need PHP 5.5+ ::class** (PHP >=7.4) — Use the `Model::class` constant in relations and queries; it works on every PHP version Yii2 supports (7.4 through 8.x), unlike older string class names.

## Security

- **Keep untrusted input out of the SQL string** — Treat all request input reaching a query as hostile: pass it only through hash conditions or bound named parameters, never interpolated into the condition string, and validate it through model rules first.

## Testing

- Activation and decision behavior are verified in `eval/scenarios/yii2/active-record.yaml`.

## Additional resources

- [references/anti-patterns.md](references/anti-patterns.md)
- [references/core.md](references/core.md)
- [references/examples.md](references/examples.md)
- [references/pitfalls.md](references/pitfalls.md)
- [references/recipes.md](references/recipes.md)
- [references/version-differences.md](references/version-differences.md)

## Knowledge graph

**Prerequisites:** [yii2/structure-basics](../../yii2/structure-basics/SKILL.md)  

<!-- graph-fragment: graph/fragments/yii2/active-record.yaml -->
