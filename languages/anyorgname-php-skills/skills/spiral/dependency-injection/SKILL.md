---
name: dependency-injection
description: >-
  Resolve dependencies with the Spiral container — constructor injection, bootloader bindings,
  singletons, and request-scoped services. Use when the user wants to bind an interface to a
  concrete implementation in the Spiral container via a bootloader; the user needs to inject a
  service into a Spiral class through constructor injection resolved by the container; the user
  needs to decide whether a Spiral service should be a shared singleton or a request-scoped
  instance. Keywords: spiral, dependency-injection, container, bootloaders, singletons, scopes.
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
    - dependency-injection
    - container
    - bootloaders
    - singletons
    - scopes
    - psr11
    - scope
    - state
    - factory
  related:
    - php/typed-properties
    - spiral/cycle-orm
    - spiral/framework-structure
  quality:
    score: 100
    display: 100 / 100
    computed-at: deterministic
---

<!-- generated: do not edit — source: knowledge/atoms/spiral/dependency-injection/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Spiral Dependency Injection

## When to use

- The user wants to bind an interface to a concrete implementation in the Spiral container via a bootloader.
- The user needs to inject a service into a Spiral class through constructor injection resolved by the container.
- The user needs to decide whether a Spiral service should be a shared singleton or a request-scoped instance.

## When NOT to use

- Do not apply Spiral's bootloader and scope semantics to a different PSR-11 container such as Symfony or PHP-DI.
- Do not use the container to pass simple local values or DTOs that a caller can construct directly.

## Core guidance

- **Bind interfaces to implementations in a bootloader** — Register `[MailerInterface::class => SmtpMailer::class]` in a bootloader's
`defineBindings()` so callers can depend on the interface and swap the implementation.
- **Prefer constructor injection over service location** — Declare dependencies as typed constructor parameters and let the container autowire
them, rather than pulling services from the container inside methods.
- **Make a service a singleton only when it is stateless** — Register a service via `defineSingletons()` (or the Singleton interface) only when it
holds no per-request state; otherwise leave it as a fresh, autowired instance.

## Quick recipe

1. Declare `MailerInterface` and a concrete `SmtpMailer implements MailerInterface`
so consumers can depend on the abstraction. (verify: The implementation satisfies the interface type)
2. In a bootloader `defineBindings()`, return `[MailerInterface::class => SmtpMailer::class]`
and register the bootloader in the Kernel. (verify: The container resolves MailerInterface to SmtpMailer)
3. Type-hint `MailerInterface $mailer` in the consuming class constructor and let the
container autowire the bound implementation. (verify: The consumer receives an SmtpMailer without calling the container itself)

## Best practices

- When a service needs config or computed arguments, bind it with a factory closure in
the bootloader rather than autowiring a partially-configured object
- Obtain request-scoped services (the current request, user context) through the
container scope for that request instead of injecting them into a singleton

## Anti-patterns

| Anti-pattern | Why it fails | Do instead |
| --- | --- | --- |
| Registering every service as a singleton | Stateful services registered as singletons leak state across requests in the worker, causing subtle cross-request bugs. | Reserve singletons for genuinely stateless services; let stateful ones be constructed per use or per scope. |
| Constructing services with new inside consumers | Direct construction bypasses container bindings and configuration and makes the dependency impossible to swap or fake. | Depend on the interface and let the container supply the bound implementation. |
| Pulling services from the container at runtime | Service location hides dependencies, defeats autowiring, and makes the class hard to test in isolation. | Declare the dependency as a typed constructor parameter and let the container inject it. |

See [references/anti-patterns.md](references/anti-patterns.md).

## Common mistakes

1. **Capturing a scoped service inside a singleton** — Injecting a request-scoped service into a singleton constructor captures the first request's instance forever. Fix: Resolve the scoped service on demand from the scope, or pass it as a method argument, not a constructor dependency of a singleton.
2. **Injecting a singleton that holds request state** — A singleton that stores request-scoped data serves that data to later requests in the worker. Fix: Keep singletons stateless, or resolve the stateful part from the request scope instead.
3. **Injecting an interface with no binding** — Type-hinting an interface the container cannot resolve throws a container exception at resolution time. Fix: Bind the interface to an implementation in a bootloader before injecting it.

## Version notes

- **Spiral 3 refined container scopes** — Spiral 3 reworked container scopes and attribute-based injection, formalizing request and other named scopes.

## Security

- Not applicable — no I/O, auth, or untrusted input.

## Testing

- Activation and decision behavior are verified in `eval/scenarios/spiral/dependency-injection.yaml`.

## Additional resources

- [references/anti-patterns.md](references/anti-patterns.md)
- [references/core.md](references/core.md)
- [references/examples.md](references/examples.md)
- [references/pitfalls.md](references/pitfalls.md)
- [references/recipes.md](references/recipes.md)
- [references/version-differences.md](references/version-differences.md)

## Knowledge graph

**Related:** [php/typed-properties](../../php/typed-properties/SKILL.md), [spiral/cycle-orm](../../spiral/cycle-orm/SKILL.md), [spiral/framework-structure](../../spiral/framework-structure/SKILL.md)  

<!-- graph-fragment: graph/fragments/spiral/dependency-injection.yaml -->
