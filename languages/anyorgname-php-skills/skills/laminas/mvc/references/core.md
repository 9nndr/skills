---
parent-skill: mvc
purpose: core
layer: 2
load-when: Agent needs the mental model and key abstractions
---
<!-- generated: do not edit — source: knowledge/atoms/laminas/mvc/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Core guidance: Laminas MVC

## Register controllers through factories, not the invokables map

Register every controller under the `controllers` config key with a factory
(or `ReflectionBasedAbstractFactory`) so its dependencies are injected.

**Why:** Controllers pulled from the container without a factory cannot receive
constructor dependencies, which pushes teams toward service-location anti-patterns.

## Attach cross-cutting logic as MvcEvent listeners

Attach listeners to `MvcEvent` events (`EVENT_BOOTSTRAP`, `EVENT_ROUTE`,
`EVENT_DISPATCH`, `EVENT_DISPATCH_ERROR`) from `Module::onBootstrap()` rather
than embedding cross-cutting logic in controllers.

**Why:** The event manager centralizes concerns like authentication, logging, and error
handling so they run once per request regardless of which controller dispatches.

## Pick the route type that matches the URL shape

Use a `Literal` route for a fixed path, `Segment` for paths with parameters,
and nest routes with `child_routes` and `may_terminate` for shared prefixes.

**Why:** Choosing the narrowest matching route type keeps the router config readable and
avoids over-broad segment patterns that swallow unintended URLs.

## Declare a module's services under service_manager

Register a module's domain services under the `service_manager` key of its
`module.config.php` and let controller factories pull them from the container.

**Why:** Keeping service wiring in config, not in `new` calls, lets the container manage
lifetimes and lets other modules override or decorate a service by config alone.
