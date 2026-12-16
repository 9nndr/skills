---
name: service-container
description: >-
  Understand the Symfony service container fundamentals — services.yaml, service ids, public vs
  private services, aliases, argument binding, and a tour of tags. Use when the user needs to bind a
  scalar or service argument to services via services.yaml binding or an alias; the user needs to
  register or configure a service in the Symfony service container via services.yaml; the user asks
  about Symfony service ids, aliases, or whether a service should be public or private. Keywords:
  service-container, symfony, services-yaml, service-id, alias, binding.
license: MIT
metadata:
  author: php-skills/maintainers
  skillSchemaVersion: 2
  version: 1.0.0
  tier: '1'
  pack: symfony
  status: stable
  maturity: stable
  trust:
    score: 1
    label: production-ready
    policy: activate-freely
  lifecycle: active
  review-by: '2027-06-01'
  php: '>=8.1'
  framework: symfony
  framework-min: '6.4'
  framework-max: 7.x
  tags:
    - service-container
    - symfony
    - services-yaml
    - service-id
    - alias
    - binding
    - visibility
    - error-handling
    - autoloading
    - tags
  related:
    - laravel/service-container
    - symfony/dependency-injection
  quality:
    score: 100
    display: 100 / 100
    computed-at: deterministic
---

<!-- generated: do not edit — source: knowledge/atoms/symfony/service-container/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Symfony Service Container Basics

## When to use

- The user needs to bind a scalar or service argument to services via services.yaml binding or an alias.
- The user needs to register or configure a service in the Symfony service container via services.yaml.
- The user asks about Symfony service ids, aliases, or whether a service should be public or private.

## When NOT to use

- Do not use this basics skill for compiler passes, tagged-service collection, decorators, factories, or lazy services — those belong to symfony/dependency-injection.
- Do not apply this skill to Laravel, PHP-DI, or PSR-11 containers from other ecosystems.

## Core guidance

- **Use the FQCN as the service id** — Register services under their fully-qualified class name as the id (the default
when `App\` is loaded via a resource glob), and reference them by that class
name rather than inventing short string ids.
- **Keep services private by default** — Leave services private (the default under `_defaults`) and reference them by
injection; make a service public only when it must be fetched from the container
by id, which is rare in application code.

## Quick recipe

1. In `config/services.yaml`, ensure `_defaults` sets `autowire: true`,
`autoconfigure: true`, and `public: false`, and that `App\:` loads `../src/`. (verify: New classes under `src/` are picked up as private, autowired services)
2. Create the service class under `src/` with constructor dependencies type-hinted;
the resource glob registers it under its FQCN id with no explicit entry. (verify: `debug:container App\Service\Foo` shows the service as private and autowired)
3. For any scalar or ambiguous argument, add a `_defaults.bind` entry (e.g.
`$projectDir: '%kernel.project_dir%'`) or an interface alias, rather than a full
per-service definition. (verify: The service constructs correctly and `debug:container` shows the bound value)

## Best practices

- When code depends on an interface, add an alias mapping the interface id to the
chosen concrete service id so type-hints on that interface resolve to one
implementation
- Supply values the container cannot infer — scalars, env references, or specific
services — with a `_defaults.bind` entry keyed by `$argumentName` or by type,
rather than writing a full per-service definition
- Register application services in bulk with a single `App\:` `resource:` glob and
an `exclude:` list, instead of declaring each class individually in services.yaml
- Recognize that a service tag labels a service for a subsystem (e.g

## Anti-patterns

| Anti-pattern | Why it fails | Do instead |
| --- | --- | --- |
| Making services public to fetch them by id | Public services turn the container into a service locator, hide real<br>dependencies, and prevent the compiler from inlining and optimizing them. | Keep services private and inject them via constructors; reserve `public: true`<br>for the rare service an external framework boundary must resolve by id. |
| Hardcoding config as literal service arguments | Literal config is baked into the compiled container, cannot vary per environment,<br>and leaks secrets into version control. | Reference parameters and env vars — `%kernel.project_dir%`, `%env(DATABASE_URL)%`<br>— via a bind or argument, keeping values out of the definition. |
| Inventing short string ids for services | Non-FQCN ids break type-based autowiring, force consumers to hardcode magic<br>strings, and drift from the class they name. | Register services under their FQCN id (the glob default) and reference them by<br>the class name so autowiring resolves them by type. |

See [references/anti-patterns.md](references/anti-patterns.md).

## Common mistakes

1. **Re-declaring a service already loaded by the glob** — Adding an explicit `App\Service\Foo:` entry for a class already covered by the
`App\:` resource glob silently overrides the autowired defaults, often dropping
autowiring or visibility settings. Fix: Only add an explicit entry to change specific settings, and keep it minimal so
it inherits `_defaults`; do not duplicate the whole definition.
2. **Type-hinting an interface with no alias** — Type-hinting an interface that has no alias (or has several implementations)
raises `Cannot autowire ... references interface ... you should configure its
alias` at container compile time. Fix: Add an alias mapping the interface id to the chosen concrete service id, or
bind the specific argument to the intended implementation.
3. **Fetching a private service by id** — Calling `$container->get('App\\Service\\Foo')` on the default private service
throws `ServiceNotFoundException`, even though the class is registered. Fix: Inject the service through a constructor instead of fetching it; only mark it
`public: true` if an external caller genuinely must resolve it by id.

## Version notes

- **Symfony 6.4 LTS container defaults** (PHP >=8.1) — On Symfony 6.4 (LTS) and 7.x, the standard `services.yaml` ships `_defaults`
with `autowire: true` and `autoconfigure: true`, and services are private by
default; the `App\:` resource glob registers `src/` automatically.

## Security

- Not applicable — no I/O, auth, or untrusted input.

## Testing

- Activation and decision behavior are verified in `eval/scenarios/symfony/service-container.yaml`.

## Additional resources

- [references/anti-patterns.md](references/anti-patterns.md)
- [references/core.md](references/core.md)
- [references/examples.md](references/examples.md)
- [references/pitfalls.md](references/pitfalls.md)
- [references/recipes.md](references/recipes.md)
- [references/version-differences.md](references/version-differences.md)

## Knowledge graph

**Related:** [laravel/service-container](../../laravel/service-container/SKILL.md), [symfony/dependency-injection](../../symfony/dependency-injection/SKILL.md)  

<!-- graph-fragment: graph/fragments/symfony/service-container.yaml -->
