---
parent-skill: routing
purpose: core
layer: 2
load-when: Agent needs the mental model and key abstractions
---
<!-- generated: do not edit — source: knowledge/atoms/symfony/routing/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Core guidance: Symfony Routing

## Constrain path parameters with requirements

Add `requirements` (e.g. `['id' => '\d+']`) to any placeholder that must match a
shape, so the router rejects malformed input at match time instead of the
controller failing later.

**Why:** A requirement turns a route into a first line of input validation and prevents an
ambiguous match from swallowing a request meant for another route.

## Generate URLs from route names, never hardcode paths

Build links with the router — `$this->generateUrl('route_name', params)` in a
controller or `path('route_name')` in Twig — instead of concatenating literal URL
strings.

**Why:** Generating by name means a path change in one `#[Route]` propagates everywhere,
whereas hardcoded strings drift and break silently when a route moves.

## Name every route and group with a controller prefix

Give every route an explicit `name:` and apply a class-level `#[Route('/api/...',
name: 'api_...')]` prefix so a group shares a path segment and a name prefix in
one place.

**Why:** Named routes let you generate URLs by name instead of hardcoding paths, and a
class prefix keeps a resource's routes consistent when the base path changes.

## Restrict each route to its intended HTTP methods

Set `methods: ['GET']` (or the exact verbs) on every route rather than leaving it
open to all methods, so the router returns 405 for unsupported verbs.

**Why:** Explicit method restrictions document intent and stop a GET-only action from
silently accepting a POST, which is a common source of subtle bugs.
