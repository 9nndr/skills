---
parent-skill: routing-controllers
purpose: core
layer: 2
load-when: Agent needs the mental model and key abstractions
---
<!-- generated: do not edit — source: knowledge/atoms/drupal/routing-controllers/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Core guidance: Drupal Routing and Controllers

## Set an explicit access requirement on every route

Always set a `requirements` access rule (`_permission`, `_role`, `_entity_access`, or `_custom_access`) on each route; use `_access: 'FALSE'` for internal-only paths.

**Why:** A route without an access requirement is unreachable, and defaulting to a broad permission risks exposing the path.

## Extend ControllerBase and inject via create()

Extend `ControllerBase` and, when the controller needs services, implement `create(ContainerInterface $container)` to inject them rather than using the trait shortcuts.

**Why:** Explicit injection through `create()` keeps controllers testable, while the ControllerBase magic getters hide dependencies.

## Return a render array, not rendered HTML

Return a render array (`['#markup' => ...]` or `['#theme' => ...]`) from controller methods so Drupal can attach cache metadata and libraries.

**Why:** Returning a raw string skips the render pipeline, losing cacheability metadata and library attachment.

## Type-hint upcast route parameters

Declare dynamic path segments as `{node}` and type-hint the controller argument (`NodeInterface $node`) so Drupal upcasts the raw id into the loaded entity.

**Why:** Parameter upcasting turns an id into a validated, loaded entity and returns 404 automatically when it does not exist.
