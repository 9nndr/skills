---
parent-skill: routing
purpose: core
layer: 2
load-when: Agent needs the mental model and key abstractions
---
<!-- generated: do not edit — source: knowledge/atoms/codeigniter/routing/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Core guidance: CodeIgniter 4 Routing

## Use groups for shared prefix, namespace, and filters

Wrap related routes in `$routes->group('admin', ['filter' => 'auth'], function ($r) { ... })`
to share a URL prefix, namespace, and filter list instead of repeating them.

**Why:** Grouping removes duplication and guarantees every route in the section gets the same
prefix and cross-cutting filters.

## Name routes and reference them by name

Give routes a name via the `as` option and build URLs with `route_to('name', $id)`
instead of hardcoding path strings across views and controllers.

**Why:** Named routes decouple generated URLs from the literal path, so changing a URL only
touches Routes.php.

## Constrain segments with typed placeholders

Constrain dynamic segments with placeholders like `(:num)`, `(:alpha)`, or
`(:segment)` and pass them to the action with `$1`, `$2` in order.

**Why:** Typed placeholders reject malformed URLs at the router before the action runs,
shrinking the input the controller must defend against.
