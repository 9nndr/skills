---
parent-skill: routing-controllers
purpose: pitfalls
layer: 2
load-when: Agent hits a subtle bug or unexpected behavior
---
<!-- generated: do not edit — source: knowledge/atoms/drupal/routing-controllers/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Pitfalls: Drupal Routing and Controllers

## Route silently unreachable without a requirements block

A route with no `requirements` access rule is treated as inaccessible and returns 403 for everyone.

**Why:** Drupal denies access by default when no access requirement is declared, which looks like a broken route.

**Fix:** Add an explicit `_permission`, `_role`, `_access: 'TRUE'`, or `_custom_access` requirement to the route.

## Returning raw HTML strips cache metadata

Returning a plain string or pre-rendered HTML from a controller drops cache tags and attached libraries.

**Why:** Outside a render array Drupal cannot attach cacheability metadata, so the page is either uncacheable or serves stale output.

**Fix:** Return a render array and let Drupal render it; add `#cache` tags and contexts for correct invalidation.

## New route returns 404 until the router is rebuilt

A newly added route in routing.yml returns 404 even though the YAML is correct.

**Why:** Drupal compiles routes into a database-backed router table that is only refreshed on cache rebuild.

**Fix:** Run `drush cr` (or `drush router:rebuild`) after adding or editing routes.
