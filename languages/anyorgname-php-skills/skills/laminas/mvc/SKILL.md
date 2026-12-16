---
name: mvc
description: >-
  Structure a Laminas MVC application with modules, the MVC event lifecycle, and module.config.php —
  wiring routes, controllers, and services per module. Use when the user is adding a new module or
  organizing features into modules in a Laminas MVC application; the user needs to map a URL to a
  controller action by configuring routes in module.config.php; the user wants to run logic during
  the MVC dispatch lifecycle, such as on bootstrap, route, dispatch, or error events. Keywords:
  laminas, mvc, modules, module-config, routing, lifecycle.
license: MIT
metadata:
  author: php-skills/maintainers
  skillSchemaVersion: 2
  version: 1.0.0
  tier: '1'
  pack: laminas
  status: stable
  maturity: stable
  trust:
    score: 1
    label: production-ready
    policy: activate-freely
  lifecycle: active
  review-by: '2027-06-01'
  php: '>=8.1'
  framework: laminas
  framework-min: '3.0'
  tags:
    - laminas
    - mvc
    - modules
    - module-config
    - routing
    - lifecycle
    - mezzio
    - psr15
    - controllers
    - service-locator
    - config
    - config-cache
  related:
    - laminas/forms
    - laminas/service-manager
    - php/typed-properties
  quality:
    score: 100
    display: 100 / 100
    computed-at: deterministic
---

<!-- generated: do not edit — source: knowledge/atoms/laminas/mvc/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Laminas MVC

## When to use

- The user is adding a new module or organizing features into modules in a Laminas MVC application.
- The user needs to map a URL to a controller action by configuring routes in module.config.php.
- The user wants to run logic during the MVC dispatch lifecycle, such as on bootstrap, route, dispatch, or error events.

## When NOT to use

- Do not use this skill when the app is built on Mezzio (PSR-15 middleware pipelines) rather than the Laminas MVC controller stack.
- Do not use this skill for Symfony, Laravel, Mezzio, or plain-PHP apps; the module and MvcEvent model is Laminas MVC specific.

## Core guidance

- **Rely on config merging, override in autoload** — Declare defaults in each module's `module.config.php`; put environment or local
overrides in `config/autoload/*.local.php` (git-ignored) and `*.global.php`.
- **Split features into modules along bounded contexts** — Group controllers, routes, and services into a module per bounded context
(e.g. `Application`, `User`, `Billing`), each with its own `Module.php` and
`config/module.config.php`.

## Quick recipe

1. Create `module/User/src/Module.php` returning a `getConfig()` that requires
`config/module.config.php`, then add `'User'` to `config/modules.config.php`. (verify: `php public/index.php` boots without a missing-module error)
2. In `module.config.php`, add a `router` entry mapping the path to the controller
and action, and register the controller under `controllers` with a factory. (verify: Hitting the route dispatches the action instead of returning a 404)
3. Register the module's domain services under `service_manager` and let the
controller factory pull them from the container. (verify: The controller receives its dependency without any `new` call)

## Best practices

- Register every controller under the `controllers` config key with a factory
(or `ReflectionBasedAbstractFactory`) so its dependencies are injected
- Attach listeners to `MvcEvent` events (`EVENT_BOOTSTRAP`, `EVENT_ROUTE`,
`EVENT_DISPATCH`, `EVENT_DISPATCH_ERROR`) from `Module::onBootstrap()` rather
than embedding cross-cutting logic in controllers
- Use a `Literal` route for a fixed path, `Segment` for paths with parameters,
and nest routes with `child_routes` and `may_terminate` for shared prefixes
- Register a module's domain services under the `service_manager` key of its
`module.config.php` and let controller factories pull them from the container

## Anti-patterns

| Anti-pattern | Why it fails | Do instead |
| --- | --- | --- |
| Pulling services from the container inside a controller | Service location hides a controller's real dependencies, breaks static analysis, and makes the controller hard to test. | Declare a controller factory that resolves dependencies and passes them to the constructor. |
| Controller action containing persistence and domain logic | A fat action mixes HTTP concerns with domain logic, so it cannot be reused or unit-tested apart from the request cycle. | Keep the action thin — map input, call an injected domain service, and return a ViewModel or response. |
| Business logic in Module.php onBootstrap | onBootstrap runs on every request for the whole app, so heavy logic there slows all routes and couples the module to global bootstrap. | Attach a dedicated listener or service from onBootstrap and keep the logic in that class, invoked only for the events it needs. |

See [references/anti-patterns.md](references/anti-patterns.md).

## Common mistakes

1. **Config or route changes ignored due to a stale cache** — With `config_cache_enabled` on, edits to `module.config.php` are ignored until the cached config file is deleted. Fix: Delete `data/cache/*.php` (or disable `config_cache_enabled` in the local dev config) after changing merged config.
2. **Listener attached at wrong priority or never detached** — An MvcEvent listener attached at the default priority can run after the response is set, or a short-circuit listener that never detaches keeps intercepting later events. Fix: Set an explicit priority when attaching (higher runs first) and detach one-shot listeners after they fire, or scope them to a single event.
3. **New module missing from modules.config.php** — A module whose name is not listed in `config/modules.config.php` is never loaded, so its routes and services silently do not exist. Fix: Add the module name to `config/modules.config.php` (and clear the config cache) whenever you create a module.

## Version notes

- **Laminas MVC 3 uses the component installer for module config** — From laminas-mvc 3, `laminas-component-installer` auto-registers packages into
`config/modules.config.php`, and the MVC bundle is split into focused components.

## Security

- Not applicable — no I/O, auth, or untrusted input.

## Testing

- Activation and decision behavior are verified in `eval/scenarios/laminas/mvc.yaml`.

## Additional resources

- [references/anti-patterns.md](references/anti-patterns.md)
- [references/core.md](references/core.md)
- [references/examples.md](references/examples.md)
- [references/pitfalls.md](references/pitfalls.md)
- [references/recipes.md](references/recipes.md)
- [references/version-differences.md](references/version-differences.md)

## Knowledge graph

**Related:** [laminas/forms](../../laminas/forms/SKILL.md), [laminas/service-manager](../../laminas/service-manager/SKILL.md), [php/typed-properties](../../php/typed-properties/SKILL.md)  

<!-- graph-fragment: graph/fragments/laminas/mvc.yaml -->
