---
parent-skill: active-record
purpose: core
layer: 2
load-when: Agent needs the mental model and key abstractions
---
<!-- generated: do not edit — source: knowledge/atoms/yii2/active-record/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Core guidance: Yii2 Active Record

## Use asArray() for read-only listings

Add `->asArray()` to queries that only read data for display, so Yii2 returns plain arrays instead of hydrating full model objects.

**Why:** Skipping model hydration is markedly cheaper for large read-only result sets that never call model methods.

## Eager-load relations with with() to avoid N+1

When iterating models and touching a relation, eager-load it with `->with('relation')` instead of accessing the relation inside the loop.

**Why:** Lazy access inside a loop issues one query per row (the N+1 problem); with() batches it into a couple of queries.

## Declare relations as getX() returning a query

Define each relation as a `getOrders()` method returning `$this->hasMany(Order::class, ['user_id' => 'id'])`, then access it as the `$model->orders` property.

**Why:** The getter returns a relational query Yii2 can eager-load, while the magic property gives convenient access.

## Validate through rules() before saving

Declare validation in the model `rules()` and rely on `->validate()` (called by `->save()`) instead of validating ad hoc; use scenarios when different contexts need different rules.

**Why:** Centralized rules keep validation consistent, and save() refuses to persist an invalid model.
