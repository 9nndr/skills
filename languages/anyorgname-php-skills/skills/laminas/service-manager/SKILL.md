---
name: service-manager
description: >-
  Wire dependencies with the Laminas service manager — factories, abstract factories, delegators,
  and shared vs non-shared services in module config. Use when the user wants one factory to create
  many related services chosen by name at runtime, rather than one entry per class; the user wants
  to wrap or modify a service the container already produces without changing its factory; the user
  needs to register a class in the Laminas service manager so its dependencies are constructed and
  injected. Keywords: laminas, service-manager, dependency-injection, factories, abstract-factory,
  container.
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
    - service-manager
    - dependency-injection
    - factories
    - abstract-factory
    - container
    - config
    - service-locator
    - invokables
    - shared
    - state
    - module-config
  requires:
    - laminas/mvc
  related:
    - laminas/mvc
    - php/typed-properties
  quality:
    score: 100
    display: 100 / 100
    computed-at: deterministic
---

<!-- generated: do not edit — source: knowledge/atoms/laminas/service-manager/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Laminas Service Manager

## When to use

- The user wants one factory to create many related services chosen by name at runtime, rather than one entry per class.
- The user wants to wrap or modify a service the container already produces without changing its factory.
- The user needs to register a class in the Laminas service manager so its dependencies are constructed and injected.

## When NOT to use

- Do not use this skill for the Symfony or Laravel container, or for a PSR-11 container from another vendor; the factory and delegator API is Laminas specific.
- Do not register plain configuration scalars or constants as services; put them under the `config` key and read them where needed.

## Core guidance

- **Prefer a factory whenever a service has dependencies** — Register a service as an `invokables` entry only when its constructor takes no
arguments; the moment it needs a dependency, move it to `factories` with a
dedicated factory class implementing `FactoryInterface`.
- **Use ReflectionBasedAbstractFactory to skip boilerplate factories** — When a service's dependencies are all other container services resolvable by
type-hint, map it to `ReflectionBasedAbstractFactory::class` instead of writing
a hand-rolled factory.

## Quick recipe

1. Create a factory implementing `FactoryInterface::__invoke($container, $name, $options)`
that pulls each dependency from the container and returns the constructed service. (verify: The factory returns an instance of the intended service class)
2. In `module.config.php`, add the service under `service_manager.factories` with
the service class as the key and the factory class as the value. (verify: `$container->get(MyService::class)` resolves without a not-found error)
3. Leave the service shared for stateless collaborators; if it carries per-request
mutable state, add it to `service_manager.shared` with a value of false. (verify: A stateful service returns distinct instances across two `get()` calls)

## Best practices

- Register an abstract factory only when a set of services shares one construction
path and the exact names are not known ahead of time; implement `canCreate()`
narrowly so it does not shadow explicitly registered services
- To add cross-cutting behavior (logging, caching, events) to an existing service,
attach a delegator factory under `delegators` that wraps the produced instance,
leaving the original factory untouched
- Leave services shared (the default, one instance per container) unless a service
holds request-specific mutable state; set `shared` to false for those so each
`get()` returns a fresh instance

## Anti-patterns

| Anti-pattern | Why it fails | Do instead |
| --- | --- | --- |
| Storing plain config values as services | The container is for objects that need construction; treating it as a key-value store scatters configuration and obscures where values come from. | Put the values under the merged `config` key and inject the needed slice into services through their factories. |
| Injecting the container into a service | This turns dependency injection into service location, hiding real dependencies and coupling the class to the container. | Inject the concrete collaborators through the constructor via a factory instead of the container. |
| Newing up a service's collaborators inside its factory | Hard-constructing collaborators bypasses their own factories and configuration, so overrides, delegators, and shared lifetimes are lost. | Resolve collaborators from the passed-in container (`$container->get(...)`) so their own wiring is honored. |

See [references/anti-patterns.md](references/anti-patterns.md).

## Common mistakes

1. **Overly broad canCreate hides missing services** — An abstract factory whose `canCreate()` returns true for too many names intercepts requests for services that should have failed fast. Fix: Constrain `canCreate()` to a precise prefix or interface check so it only claims names it can genuinely build.
2. **Registering a service with dependencies as invokable** — A class listed under `invokables` is constructed with no arguments, so a required constructor dependency triggers an ArgumentCountError. Fix: Move the entry to `factories` with a factory (or ReflectionBasedAbstractFactory) that supplies the dependencies.
3. **Shared stateful service leaks state across callers** — A stateful service left shared (the default) returns the same instance to every caller, so mutations made by one caller are visible to the next. Fix: Set `shared` to false for that service, or refactor it to be stateless and pass per-call state as method arguments.

## Version notes

- **Laminas service manager 3 factories receive a PSR-11 container** — In laminas-servicemanager 3, factory signatures use `FactoryInterface` receiving a
PSR-11 `ContainerInterface`; the v2 `ServiceLocatorInterface` and `createService()`
signature are legacy and should not be used in new code.

## Security

- Not applicable — no I/O, auth, or untrusted input.

## Testing

- Activation and decision behavior are verified in `eval/scenarios/laminas/service-manager.yaml`.

## Additional resources

- [references/anti-patterns.md](references/anti-patterns.md)
- [references/core.md](references/core.md)
- [references/examples.md](references/examples.md)
- [references/pitfalls.md](references/pitfalls.md)
- [references/recipes.md](references/recipes.md)
- [references/version-differences.md](references/version-differences.md)

## Knowledge graph

**Prerequisites:** [laminas/mvc](../../laminas/mvc/SKILL.md)  
**Related:** [laminas/mvc](../../laminas/mvc/SKILL.md), [php/typed-properties](../../php/typed-properties/SKILL.md)  

<!-- graph-fragment: graph/fragments/laminas/service-manager.yaml -->
