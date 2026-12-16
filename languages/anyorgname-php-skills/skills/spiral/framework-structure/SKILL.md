---
name: framework-structure
description: >-
  Organize a Spiral application — app directory layout, bootloaders that wire the container, and the
  long-running RoadRunner runtime model. Use when the user needs to register services or configure
  the application by writing a Spiral bootloader; the user is scaffolding or organizing a Spiral
  application and needs to know the app directory layout and entry points; the user needs to account
  for Spiral running as a long-lived RoadRunner worker rather than a fresh process per request.
  Keywords: spiral, framework-structure, bootloaders, container, roadrunner, app-structure.
license: MIT
metadata:
  author: php-skills/maintainers
  skillSchemaVersion: 2
  version: 1.0.0
  tier: '1'
  pack: spiral
  status: stable
  maturity: stable
  trust:
    score: 1
    label: production-ready
    policy: activate-freely
  lifecycle: active
  review-by: '2027-06-01'
  php: '>=8.1'
  framework: spiral
  framework-min: '3.0'
  tags:
    - spiral
    - framework-structure
    - bootloaders
    - container
    - roadrunner
    - app-structure
    - php-fpm
    - scope
    - state
    - memory
    - performance
    - configuration
  related:
    - php/typed-properties
    - spiral/dependency-injection
  quality:
    score: 100
    display: 100 / 100
    computed-at: deterministic
---

<!-- generated: do not edit — source: knowledge/atoms/spiral/framework-structure/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Spiral Framework Structure

## When to use

- The user needs to register services or configure the application by writing a Spiral bootloader.
- The user is scaffolding or organizing a Spiral application and needs to know the app directory layout and entry points.
- The user needs to account for Spiral running as a long-lived RoadRunner worker rather than a fresh process per request.

## When NOT to use

- Do not apply Spiral's persistent-worker assumptions to a traditional PHP-FPM app that boots fresh each request.
- Do not use this skill to write per-request controller or domain logic; it covers application layout and boot-time wiring.

## Core guidance

- **Register services in bootloaders, not ad hoc** — Bind services and defaults inside a bootloader's `defineBindings()` /
`defineSingletons()` and list the bootloader in the Kernel, rather than
constructing services inline where they are used.
- **Keep request state out of singletons** — Never store per-request data (the current user, request payload) on a singleton
or static; resolve request-scoped services through the container scope instead.

## Quick recipe

1. Create a bootloader extending `Spiral\Boot\Bootloader\Bootloader` under
`app/src/Application/Bootloader` with the binding you want to register. (verify: The class autoloads from the conventional bootloader namespace)
2. In `defineSingletons()` return `[ReportService::class => ReportService::class]`
(or a factory closure) so the container resolves one stateless instance. (verify: The container resolves ReportService without manual construction)
3. Add the bootloader to the Kernel's application bootloader list so it boots with the
app; declare `DEPENDENCIES` if it needs another bootloader's bindings first. (verify: Resolving the service succeeds after a fresh worker start)

## Best practices

- Place code under the conventional tree — `app/src` for application code,
`app/config` for config files, and bootloaders under a dedicated namespace —
so autoloading and discovery work without extra wiring
- When a bootloader relies on another's bindings, list the dependency in its
`DEPENDENCIES` (or constructor) so Spiral boots them in the correct order
- Read environment values in a bootloader or config factory and expose them as typed
config objects, rather than calling `getenv()` deep inside services at request time

## Anti-patterns

| Anti-pattern | Why it fails | Do instead |
| --- | --- | --- |
| Global mutable state for request data | In a persistent worker, global state survives the request and corrupts subsequent ones. | Pass request data explicitly or resolve it from the request-scoped container. |
| Scattering config and code outside the app tree | Off-convention paths break discovery, autoloading, and every contributor's mental model of the project. | Keep source in app/src and config in app/config; extend paths through the standard directories config. |
| Running business logic during boot | Boot-time side effects run once per worker start and are hard to test, and they slow startup. | Bootloaders should only register bindings and config; do runtime work inside services when invoked. |

See [references/anti-patterns.md](references/anti-patterns.md).

## Common mistakes

1. **Mutable state on a singleton leaks across requests** — A singleton that stores request data keeps it for the next request in the same worker. Fix: Keep singletons stateless; resolve request-scoped data from the container scope each request.
2. **Static caches never expire in a worker** — A static property used as a cache is not reset between requests under RoadRunner. Fix: Use a proper cache service with a lifetime, or clear the static in a request-finalization hook.
3. **A bootloader not listed in the Kernel never runs** — Writing a bootloader without adding it to the Kernel's bootloader list means its bindings are never registered. Fix: Add the bootloader to the Kernel `LOAD` / `APP` list so it boots with the application.

## Version notes

- **Spiral 3 unified bootloader base and Kernel** — Spiral 3.0 consolidated bootloaders under a single Bootloader base and a Kernel-driven boot sequence with typed config factories.

## Security

- Not applicable — no I/O, auth, or untrusted input.

## Testing

- Activation and decision behavior are verified in `eval/scenarios/spiral/framework-structure.yaml`.

## Additional resources

- [references/anti-patterns.md](references/anti-patterns.md)
- [references/core.md](references/core.md)
- [references/examples.md](references/examples.md)
- [references/pitfalls.md](references/pitfalls.md)
- [references/recipes.md](references/recipes.md)
- [references/version-differences.md](references/version-differences.md)

## Knowledge graph

**Related:** [php/typed-properties](../../php/typed-properties/SKILL.md), [spiral/dependency-injection](../../spiral/dependency-injection/SKILL.md)  

<!-- graph-fragment: graph/fragments/spiral/framework-structure.yaml -->
