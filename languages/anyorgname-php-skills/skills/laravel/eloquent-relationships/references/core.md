---
parent-skill: eloquent-relationships
purpose: core
layer: 2
load-when: Agent needs the mental model and key abstractions
---
<!-- generated: do not edit — source: knowledge/atoms/laravel/eloquent-relationships/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Core guidance: Eloquent Relationships

## Constrain and select columns on eager loads

Constrain eager loads with a closure — `with(['posts' => fn ($q) => $q->where('published', true)->select(['id', 'user_id', 'title'])])` —
to load only the rows and columns you actually render.

**Why:** Unconstrained eager loads pull every related row and column into memory; scoping
the closure keeps the query and the hydrated collection small.

## Reach distant relations with hasManyThrough

Use `hasManyThrough` to reach a distant relation via an intermediate model —
a country has many posts through users — instead of loading the middle model
and looping.

**Why:** `hasManyThrough` joins the intermediate table in one query, avoiding an
N+1 walk through the middle relation.

## Use loadMissing to avoid re-querying already-loaded relations

Call `loadMissing('relation')` instead of `load('relation')` when a caller may
have already eager loaded the relation, so it is fetched at most once.

**Why:** `load()` always re-runs the relationship query, while `loadMissing()` skips
relations already present on the model, saving a redundant round trip.

## Enable preventLazyLoading in non-production to catch N+1 early

Call `Model::preventLazyLoading(! app()->isProduction())` in a service provider
so any un-eager-loaded relationship access throws during development and tests.

**Why:** Turning lazy loading into an exception surfaces N+1 problems at author time
rather than as slow queries discovered in production.
