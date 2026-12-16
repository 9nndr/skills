---
parent-skill: routing
purpose: core
layer: 2
load-when: Agent needs the mental model and key abstractions
---
<!-- generated: do not edit — source: knowledge/atoms/laravel/routing/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Core guidance: Laravel Routing

## Bind by a non-id key with an explicit column

To resolve a model by slug or uuid, declare the key in the route param
(`{post:slug}`) or override `getRouteKeyName()` on the model.

**Why:** An explicit binding column keeps lookups indexed and predictable and avoids
exposing sequential numeric ids in public URLs.

## Apply cross-cutting middleware and prefixes with route groups

Wrap related routes in `Route::middleware([...])->prefix('admin')->group(...)`
rather than repeating middleware and prefixes on every line.

**Why:** Grouping applies auth, prefixes, and name prefixes once, so a route cannot
accidentally omit an auth middleware that its siblings enforce.

## Scope nested route model binding to the parent

For nested resources, use scoped bindings (`->scopeBindings()` or a scoped
route param) so the child is resolved as belonging to the parent.

**Why:** Without scoping, `/users/{user}/posts/{post}` resolves any post by id, letting a
caller read a post that does not belong to the user in the URL.
