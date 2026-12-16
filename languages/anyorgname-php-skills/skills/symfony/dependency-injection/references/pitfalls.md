---
parent-skill: dependency-injection
purpose: pitfalls
layer: 2
load-when: Agent hits a subtle bug or unexpected behavior
---
<!-- generated: do not edit — source: knowledge/atoms/symfony/dependency-injection/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Pitfalls: Symfony Dependency Injection

## Reading env vars at container compile time

Passing a bare `getenv()` result or a compile-time constant as a service argument
bakes the value into the cached container, so later environment changes are ignored.

**Why:** The compiled container is dumped once; a raw value is frozen, whereas an
`%env(VAR)%` reference is resolved at runtime on every request.

**Fix:** Reference environment values with the `%env(VAR)%` / `#[Autowire('%env(VAR)%')]`
syntax so the container resolves them at runtime, not at compile time.

## Autowiring an interface with multiple implementations

Autowiring a type hint that has more than one implementing service fails with
"Cannot autowire ... multiple candidate services exist".

**Why:** The container cannot guess which implementation you mean when several are registered
for the same interface.

**Fix:** Add an alias for the default implementation, use `#[Autowire(service: 'app.foo')]`
on the argument, or a named autowiring alias like `Foo $primaryFoo`.

## Fetching a private service with container get

Calling `$container->get(Foo::class)` on a service that is private (the default)
throws a `ServiceNotFoundException` at runtime.

**Why:** Services are private by default and are inlined at compile time, so they are not
retrievable by id from the runtime container.

**Fix:** Inject the dependency through the constructor, or expose it via a service locator
(`#[AutowireLocator]`) instead of pulling it from the container.
