---
name: service-container
description: >-
  Bind and resolve dependencies with Laravel's service container — singletons,
  interface-to-implementation binding, contextual binding, and automatic constructor injection via
  service providers. Use when the user wants to bind an interface or abstract type to a concrete
  implementation so callers can type-hint the contract; the user wants Laravel to auto-resolve and
  inject a class's constructor dependencies instead of newing them up by hand; the user needs a
  single shared instance of a service reused for the whole request or worker lifetime. Keywords:
  service-container, dependency-injection, binding, singleton, service-provider, laravel.
license: MIT
metadata:
  author: php-skills/maintainers
  skillSchemaVersion: 2
  version: 1.0.0
  tier: '1'
  pack: laravel
  status: stable
  maturity: stable
  trust:
    score: 1
    label: production-ready
    policy: activate-freely
  lifecycle: active
  review-by: '2027-06-01'
  php: '>=8.1'
  framework: laravel
  framework-min: '10.0'
  tags:
    - service-container
    - dependency-injection
    - binding
    - singleton
    - service-provider
    - laravel
    - config
    - service-locator
    - resolution
    - register
    - boot
    - scoped
  related:
    - ai-rules/strategy-framework-conventions
    - php/typed-properties
    - symfony/dependency-injection
    - symfony/service-container
  quality:
    score: 100
    display: 100 / 100
    computed-at: deterministic
---

<!-- generated: do not edit — source: knowledge/atoms/laravel/service-container/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Laravel Service Container

## When to use

- The user wants to bind an interface or abstract type to a concrete implementation so callers can type-hint the contract.
- The user wants Laravel to auto-resolve and inject a class's constructor dependencies instead of newing them up by hand.
- The user needs a single shared instance of a service reused for the whole request or worker lifetime.

## When NOT to use

- Do not use the container to stash plain config scalars or arrays; use the config repository or env for values.
- Do not reach for the container to justify calling app() everywhere as a global service locator; prefer constructor injection.

## Core guidance

- **Choose bind for fresh instances, singleton for shared state** — Use `bind()` when each resolution should return a fresh instance, and
`singleton()` when one instance must be shared for the whole request or worker.
- **Bind interfaces to implementations so callers depend on contracts** — Register `$app->bind(ReportGenerator::class, PdfReportGenerator::class)` and
type-hint the interface in consumers so the concrete class stays swappable.

## Quick recipe

1. Declare the contract (`interface ReportGenerator`) and a concrete class
(`class PdfReportGenerator implements ReportGenerator`). (verify: `class_implements(PdfReportGenerator::class)` includes `ReportGenerator`)
2. In a service provider's `register()`, call
`$this->app->bind(ReportGenerator::class, PdfReportGenerator::class)`. (verify: `app(ReportGenerator::class)` returns a `PdfReportGenerator`)
3. Type-hint `ReportGenerator` in a controller or service constructor and let the container inject it. (verify: The consumer receives a working implementation without any `new` or `app()` call)

## Best practices

- For classes with only concrete, type-hinted constructor dependencies, add no
binding at all — the container resolves them automatically via reflection
- When two classes need the same interface resolved to different concretes, use
`$app->when(A::class)->needs(Filesystem::class)->give(...)` rather than a global bind
- Put container bindings in the `register()` method of a service provider; reserve
`boot()` for logic that depends on other services already being registered

## Anti-patterns

| Anti-pattern | Why it fails | Do instead |
| --- | --- | --- |
| Adding bindings the container could autowire | Redundant bindings bloat service providers and drift from the constructor whenever a dependency changes. | Delete the binding and rely on automatic resolution; keep bindings only for interfaces, primitives, or custom construction. |
| Using app() as a global service locator | Service-locator calls hide a class's real dependencies and make it impossible to see or mock them from the signature. | Declare the dependency in the constructor so it is explicit and injected by the container. |
| Newing up dependencies inside the class | Hard-coding `new` bypasses the container, so the dependency cannot be swapped, mocked, or reconfigured. | Type-hint the dependency in the constructor and let the container inject it. |

See [references/anti-patterns.md](references/anti-patterns.md).

## Common mistakes

1. **Resolving services inside register() causes ordering bugs** — Calling `$this->app->make()` or resolving another service inside a provider's
`register()` can fail because that service's provider may not be registered yet. Fix: Move resolution into `boot()`, which runs only after every provider has registered its bindings.
2. **Singletons holding request state leak across requests on workers** — A `singleton()` that stores request-specific state keeps that state between
requests under a long-lived worker (Octane, queue worker). Fix: Keep singletons stateless, or use `scoped()` bindings (Laravel 9+) so the
instance is rebuilt per request/job lifecycle.
3. **Resolving an unbound interface throws BindingResolutionException** — Type-hinting an interface that has no binding makes the container throw
`BindingResolutionException` because it cannot instantiate an interface. Fix: Bind the interface to a concrete in a service provider's `register()`, or
type-hint the concrete class directly if only one implementation exists.

## Version notes

- **scoped() bindings available from Laravel 9** — `$app->scoped()` registers a binding resolved once per request/job lifecycle and
reset between them; it is available from Laravel 9 and useful under Octane.

## Security

- Not applicable — no I/O, auth, or untrusted input.

## Testing

- Activation and decision behavior are verified in `eval/scenarios/laravel/service-container.yaml`.

## Additional resources

- [references/anti-patterns.md](references/anti-patterns.md)
- [references/core.md](references/core.md)
- [references/examples.md](references/examples.md)
- [references/pitfalls.md](references/pitfalls.md)
- [references/recipes.md](references/recipes.md)
- [references/version-differences.md](references/version-differences.md)

## Knowledge graph

**Related:** [ai-rules/strategy-framework-conventions](../../ai-rules/strategy-framework-conventions/SKILL.md), [php/typed-properties](../../php/typed-properties/SKILL.md), [symfony/dependency-injection](../../symfony/dependency-injection/SKILL.md), [symfony/service-container](../../symfony/service-container/SKILL.md)  

<!-- graph-fragment: graph/fragments/laravel/service-container.yaml -->
