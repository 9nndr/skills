---
parent-skill: autowiring
purpose: pitfalls
layer: 2
load-when: Agent hits a subtle bug or unexpected behavior
---
<!-- generated: do not edit — source: knowledge/atoms/symfony/autowiring/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Pitfalls: Symfony Autowiring

## Type-hinting a concrete class instead of its interface

Type-hinting a concrete class (e.g. `SmsNotifier`) works only if that exact class
is registered; if the service is aliased under an interface but the concrete id
was removed or made abstract, autowiring fails to find it.

**Why:** Autowiring resolves by the exact type-hint; depending on a concrete class couples
the consumer to one implementation and misses interface aliases.

**Fix:** Type-hint the interface and rely on its autowiring alias, so implementations can
change without touching consumers.

## Ambiguous interface with several implementations

Type-hinting an interface that two or more services implement throws
`Cannot autowire ... multiple services implement ...` at container compile time.

**Why:** Autowiring resolves one service per type; with several candidates it cannot pick
one on its own.

**Fix:** Add an autowiring alias for the default implementation and use
`#[Autowire(service: ...)]` (or named binding) for consumers that need another.

## Expecting a scalar argument to autowire

A `string $apiKey` or `int $timeout` constructor argument fails with
`Cannot autowire ... argument ... it is type-hinted string` because scalars have
no service type to resolve.

**Why:** Autowiring matches services by class/interface; a scalar has no type identity in
the container to look up.

**Fix:** Provide the value with `#[Autowire('%env(API_KEY)%')]` on the argument or a
`_defaults.bind` entry keyed by `$apiKey`.
