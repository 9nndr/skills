---
name: autowiring
description: >-
  Resolve service dependencies automatically in Symfony — type-based resolution, autoconfigure, the
  #[Autowire] attribute, named-argument binding, autowiring aliases, and common autowiring errors.
  Use when the user needs to inject a specific value or service into a constructor argument with
  the; the user hits a "cannot autowire" or ambiguous-service error and needs to resolve it; the
  user wants Symfony to resolve a service's constructor dependencies automatically by type.
  Keywords: autowiring, symfony, autoconfigure, type-resolution, autowire-attribute, binding.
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
    - autowiring
    - symfony
    - autoconfigure
    - type-resolution
    - autowire-attribute
    - binding
    - error-handling
    - alias
    - tags
    - debugging
  requires:
    - symfony/dependency-injection
  quality:
    score: 100
    display: 100 / 100
    computed-at: deterministic
---

<!-- generated: do not edit — source: knowledge/atoms/symfony/autowiring/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Symfony Autowiring

## When to use

- The user needs to inject a specific value or service into a constructor argument with the
- The user hits a "cannot autowire" or ambiguous-service error and needs to resolve it.
- The user wants Symfony to resolve a service's constructor dependencies automatically by type.

## When NOT to use

- Do not apply Symfony autowiring rules to Laravel's automatic resolution or other DI containers.
- Do not expect autowiring to supply plain scalars, arrays, or env values — those need an explicit bind or

## Core guidance

- **Let autoconfigure apply tags and defaults** — Keep `autoconfigure: true` so Symfony applies standard tags and interface-based
defaults (event subscribers, Twig extensions, command handlers) automatically
based on the interfaces a class implements.
- **Type-hint services and let autowiring resolve them** — Declare each dependency with its class or interface type on the constructor and
rely on autowiring to inject the matching service; do not list arguments in
services.yaml when the type alone is enough.

## Quick recipe

1. Type-hint the constructor argument with the interface (e.g. `LoggerInterface`)
and keep `autowire: true` so the container attempts type resolution. (verify: `debug:autowiring LoggerInterface` lists the interface as autowirable)
2. If the interface has more than one implementation, alias it to the default in
services.yaml (`App\Notifier\NotifierInterface: '@App\Notifier\SmsNotifier'`). (verify: Services type-hinting the interface receive the aliased implementation)
3. Where a specific consumer needs a non-default implementation, annotate that one
argument with `#[Autowire(service: 'App\\Notifier\\EmailNotifier')]`. (verify: That consumer gets the overridden service; others keep the aliased default)

## Best practices

- For every interface used as a type-hint, ensure exactly one autowiring alias maps
it to the chosen implementation; when several implementations exist, alias the
default and use `#[Autowire(service: ...)]` for the exceptions
- When one argument needs a specific service, an env value, or a parameter that
type alone cannot resolve, annotate just that parameter with `#[Autowire(...)]`
rather than writing a full service definition
- When autowiring cannot resolve a type, run `php bin/console debug:autowiring
<Type>` to see which service or alias (if any) satisfies it, then add the missing
alias, bind, or `#[Autowire]` accordingly
- When two services share a type or an argument is a scalar, bind by the argument
name — `bind: { $primaryMailer: '@app.mailer.primary' }` — so autowiring picks
the right value for that parameter name across services

## Anti-patterns

| Anti-pattern | Why it fails | Do instead |
| --- | --- | --- |
| Turning off autowiring to silence an error | Disabling autowiring forces you to hand-wire every argument and hides the real<br>problem — usually a missing alias or an ambiguous type. | Keep autowiring on and fix the root cause: add the interface alias, a named bind,<br>or an `#[Autowire]` override for the specific argument. |
| Hand-writing full definitions autowiring could infer | A hand-written argument list duplicates the constructor signature and silently<br>drifts when the constructor changes, breaking at runtime. | Delete the explicit arguments and let autowiring resolve them; keep only the<br>entries for values the container cannot infer. |
| Autowiring via | Setter autowiring produces partially-constructed objects, makes dependencies<br>optional-looking, and hides them from the constructor contract. | Inject required dependencies through the constructor and reserve `#[Required]`<br>setters for the rare case of breaking a genuine circular dependency. |

See [references/anti-patterns.md](references/anti-patterns.md).

## Common mistakes

1. **Type-hinting a concrete class instead of its interface** — Type-hinting a concrete class (e.g. `SmsNotifier`) works only if that exact class
is registered; if the service is aliased under an interface but the concrete id
was removed or made abstract, autowiring fails to find it. Fix: Type-hint the interface and rely on its autowiring alias, so implementations can
change without touching consumers.
2. **Ambiguous interface with several implementations** — Type-hinting an interface that two or more services implement throws
`Cannot autowire ... multiple services implement ...` at container compile time. Fix: Add an autowiring alias for the default implementation and use
`#[Autowire(service: ...)]` (or named binding) for consumers that need another.
3. **Expecting a scalar argument to autowire** — A `string $apiKey` or `int $timeout` constructor argument fails with
`Cannot autowire ... argument ... it is type-hinted string` because scalars have
no service type to resolve. Fix: Provide the value with `#[Autowire('%env(API_KEY)%')]` on the argument or a
`_defaults.bind` entry keyed by `$apiKey`.

## Version notes

- **#[Autowire] parameters on Symfony 6.4 LTS** (PHP >=8.1) — Symfony 6.4 (LTS) and 7.x support `#[Autowire]` with `service:`, `expression:`,
`env:`, and `param:` targets, letting you steer a single argument inline. Before
5.3, autowiring overrides had to live in services.yaml.

## Security

- Not applicable — no I/O, auth, or untrusted input.

## Testing

- Activation and decision behavior are verified in `eval/scenarios/symfony/autowiring.yaml`.

## Additional resources

- [references/anti-patterns.md](references/anti-patterns.md)
- [references/core.md](references/core.md)
- [references/examples.md](references/examples.md)
- [references/pitfalls.md](references/pitfalls.md)
- [references/recipes.md](references/recipes.md)
- [references/version-differences.md](references/version-differences.md)

## Knowledge graph

**Prerequisites:** [symfony/dependency-injection](../../symfony/dependency-injection/SKILL.md)  

<!-- graph-fragment: graph/fragments/symfony/autowiring.yaml -->
