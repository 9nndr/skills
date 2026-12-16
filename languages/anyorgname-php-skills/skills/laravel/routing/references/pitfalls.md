---
parent-skill: routing
purpose: pitfalls
layer: 2
load-when: Agent hits a subtle bug or unexpected behavior
---
<!-- generated: do not edit — source: knowledge/atoms/laravel/routing/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Pitfalls: Laravel Routing

## A single closure route breaks route:cache

Leaving even one closure route in the app makes `php artisan route:cache` fail
with a "Unable to prepare route for serialization" error.

**Why:** Closures cannot be serialized, so one closure disables caching for the entire route table.

**Fix:** Move the closure into a controller action or an invokable controller and
reference it as `[Controller::class, 'method']` so the route serializes.

## A wildcard route shadows a static route

Declaring `/users/{user}` before `/users/create` makes the wildcard match
first, so `create` is treated as a user id and never reaches its handler.

**Why:** Laravel matches routes in registration order, so a broad pattern registered earlier wins over a specific one.

**Fix:** Register static and more specific routes before wildcard routes, or constrain
the wildcard with `->whereNumber('user')` so `create` cannot match it.

## New routes 404 because the route cache is stale

After adding a route, the app keeps returning 404 for it because a cached route
file from a previous deploy is still being served.

**Why:** When a route cache exists, Laravel ignores the route files and serves only the compiled cache until it is rebuilt.

**Fix:** Run `php artisan route:clear` in development and `route:cache` on every deploy so
the compiled route table always reflects the current route files.

## Unscoped nested binding leaks other users' records

A nested route like `/users/{user}/posts/{post}` without scoped bindings resolves
the post by global id, so any user's post id in the URL is returned.

**Why:** Default model binding resolves each param independently, ignoring the parent relationship in the URL.

**Fix:** Enable `->scopeBindings()` (or use a scoped param) so the child is queried
through the parent relationship, and still authorize the resolved model.
