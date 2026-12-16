---
name: dependency-injection
description: >-
  Wire services with the Symfony DI container — autowiring, autoconfiguration, service definitions,
  tagged services, factories, and compiler passes. Use when the user must bind scalar arguments,
  inject a specific service, or build a service through a factory in the Symfony container; the user
  wants to collect many implementations of an interface via tagged services or inject a lazy service
  locator in Symfony; the user needs to register or wire a service into the Symfony dependency
  injection container via autowiring or an explicit definition. Keywords: dependency-injection,
  symfony, autowiring, service-container, tagged-services, compiler-pass.
license: MIT
metadata:
  author: php-skills/maintainers
  skillSchemaVersion: 2
  version: 1.0.0
  tier: '2'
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
    - dependency-injection
    - symfony
    - autowiring
    - service-container
    - tagged-services
    - compiler-pass
    - framework
    - service-locator
    - binding
    - checklist
    - env
    - autoconfiguration
  requires:
    - php/typed-properties
  related:
    - ai-rules/strategy-framework-conventions
    - laravel/service-container
    - php/attributes
    - symfony/routing
    - symfony/service-container
  quality:
    score: 100
    display: 100 / 100
    computed-at: deterministic
  contract:
    contractVersion: 1
    inputs: 1
    outputs: 1
    confidence: 0.92
    risk: medium
    produces:
      - di.services-wired
    requires:
      - stack.symfony
---

<!-- generated: do not edit — source: knowledge/atoms/symfony/dependency-injection/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Symfony Dependency Injection

## When to use

- The user must bind scalar arguments, inject a specific service, or build a service through a factory in the Symfony container.
- The user wants to collect many implementations of an interface via tagged services or inject a lazy service locator in Symfony.
- The user needs to register or wire a service into the Symfony dependency injection container via autowiring or an explicit definition.

## When NOT to use

- Do not use this skill when the project runs on Laravel, plain PHP, or another framework whose container has different semantics.
- Do not reach for the container for a pure, stateless helper that has no dependencies and no configuration.

## Core guidance

- **Prefer autowiring over hand-written definitions** — Let autowiring and autoconfiguration resolve constructor dependencies by type;
add an explicit definition in `services.yaml` only for the arguments the container
cannot infer, such as scalars, aliases, or factory-built services.

## Decision Engine

> Walk this section before choosing an implementation path.

```text
How should this service be wired into the container?
├── Plain public constructor, deps resolvable by type: → autowire — rely on autowiring/autoconfiguration, no explicit definition
├── Needs a scalar, a specific service, or an env value: → explicit definition — bind the argument with
├── Construction needs logic or another object builds it: → factory — configure a factory service or static factory method
└── Many implementations of one contract to collect: → tagged services — collect via
```

**Full engine:** [references/decision-engine.md](references/decision-engine.md) — Decision Tree, Priority Matrix, Decision Table.

## Workflows

### Workflow: Register Compiler Pass

```text
Progress:
- [ ] Create a class implementing `CompilerPassInterface` and, in `process(ContainerBuilder $container)`,
read tagged service ids with `$container->findTaggedServiceIds('app.handler')`
- [ ] Add the pass from `Kernel::build(ContainerBuilder $container)` (or a bundle's
`build()`), optionally choosing a `PassConfig` type such as `TYPE_BEFORE_OPTIMIZATION`
- [ ] In the pass, wire the collected ids into the consumer with
`$container->getDefinition($id)->addMethodCall(...)` or `setArgument(...)`, then
confirm with `bin/console debug:container` that the arguments were injected
```

1. Create a class implementing `CompilerPassInterface` and, in `process(ContainerBuilder $container)`,
read tagged service ids with `$container->findTaggedServiceIds('app.handler')`.
   - Verify: The pass sees every service carrying the target tag
2. Add the pass from `Kernel::build(ContainerBuilder $container)` (or a bundle's
`build()`), optionally choosing a `PassConfig` type such as `TYPE_BEFORE_OPTIMIZATION`.
   - Verify: The pass runs during container compilation, before the cache is dumped
3. In the pass, wire the collected ids into the consumer with
`$container->getDefinition($id)->addMethodCall(...)` or `setArgument(...)`, then
confirm with `bin/console debug:container` that the arguments were injected.
   - Verify: `debug:container` shows the consumer receiving the tagged services

### Workflow: Collect Tagged Services

```text
Progress:
- [ ] Declare the shared contract (e.g
- [ ] Annotate each strategy with `#[AsTaggedItem(index: 'sms', priority: 10)]` to set a
lookup key and ordering, so consumers can select or iterate deterministically
- [ ] Inject the set with `#[AutowireLocator(Notifier::class)]` for on-demand lookup or
`#[AutowireIterator(Notifier::class)]` to loop over every strategy
```

1. Declare the shared contract (e.g. `interface Notifier`) that every strategy
implements, then let `_instanceof` autoconfigure the tag on all implementors.
   - Verify: Each implementation resolves to a service tagged for the interface
2. Annotate each strategy with `#[AsTaggedItem(index: 'sms', priority: 10)]` to set a
lookup key and ordering, so consumers can select or iterate deterministically.
   - Verify: `iterator_to_array()` over the collection returns items in priority order
3. Inject the set with `#[AutowireLocator(Notifier::class)]` for on-demand lookup or
`#[AutowireIterator(Notifier::class)]` to loop over every strategy.
   - Verify: The consumer receives all tagged implementations without a manual list

## Best practices

- When one constructor argument needs a specific service, parameter, or environment
value, annotate that parameter with `#[Autowire(...)]` instead of writing a full
service definition for the whole class
- Bind recurring scalar arguments (an API key, a boolean flag) once under
`services._defaults.bind` keyed by `string $argName`, rather than repeating an
`arguments:` block on every service that needs the value
- Configure a `factory:` when a service is built by another object or static method,
chosen at runtime, or needs logic that a constructor cannot express; reserve plain
autowiring for services with a simple public constructor
- Add `lazy: true` (or `#[Autowire(lazy: true)]`) to a service that is costly to build
but seldom called on a given request, so the container returns a proxy and defers
instantiation until first use
- Collect all implementations of a contract with `#[AutowireIterator]` (eager) or
`#[AutowireLocator]` (lazy) instead of listing each service by hand; use
`#[AsTaggedItem]` to control priority or a lookup key

## Anti-patterns

| Anti-pattern | Why it fails | Do instead |
| --- | --- | --- |
| Injecting the whole container | It hides real dependencies, defeats compile-time checks, blocks autowiring, and turns<br>the class into a service-locator that is hard to test. | Inject the concrete collaborators through the constructor; if you truly need on-demand<br>access to a fixed set, inject a scoped `#[AutowireLocator]`, not the container. |
| Instantiating collaborators with new inside a service | Hard-constructing a collaborator bypasses the container, so it cannot be decorated,<br>mocked, or reconfigured, and shared state is duplicated per instance. | Declare the collaborator as a constructor argument and let autowiring supply the<br>container-managed instance. |
| Using setter injection for required dependencies | Setter injection allows a half-constructed object with null collaborators, deferring<br>failures to call time instead of catching them at construction. | Pass required dependencies through the constructor; reserve setter/method calls for<br>genuinely optional or circular wiring. |

See [references/anti-patterns.md](references/anti-patterns.md).

## Debugging

1. **Reading env vars at container compile time** — The compiled container is dumped once; a raw value is frozen, whereas an
`%env(VAR)%` reference is resolved at runtime on every request. Fix: Reference environment values with the `%env(VAR)%` / `#[Autowire('%env(VAR)%')]`
syntax so the container resolves them at runtime, not at compile time.
2. **Autowiring an interface with multiple implementations** — The container cannot guess which implementation you mean when several are registered
for the same interface. Fix: Add an alias for the default implementation, use `#[Autowire(service: 'app.foo')]`
on the argument, or a named autowiring alias like `Foo $primaryFoo`.
3. **Fetching a private service with container get** — Services are private by default and are inlined at compile time, so they are not
retrievable by id from the runtime container. Fix: Inject the dependency through the constructor, or expose it via a service locator
(`#[AutowireLocator]`) instead of pulling it from the container.

## Performance notes

- **Mark expensive rarely-used services lazy** — Add `lazy: true` (or `#[Autowire(lazy: true)]`) to a service that is costly to build
but seldom called on a given request, so the container returns a proxy and defers
instantiation until first use.

## Production checklist

- [ ] Run `bin/console debug:container` and `debug:autowiring` to confirm each service is
registered, wired, and reachable before shipping.
- [ ] Check that secrets and per-environment values are injected via `%env(VAR)%`
references, never baked in as compile-time literals.
- [ ] Ensure no application service type-hints `ContainerInterface`; dependencies are
explicit constructor arguments or a scoped service locator.
- [ ] Confirm `_defaults` sets `autowire: true`, `autoconfigure: true`, and `public: false`
so services stay private and type-driven by default.
- [ ] For any tagged-service collection whose order matters, verify each item declares a
`priority` (via `#[AsTaggedItem]` or the tag) so iteration is deterministic.

## Version notes

- **Symfony 6.4 LTS autowiring attributes** (PHP >=8.1) — Symfony 6.4 (LTS) ships the attribute-first DI surface — `#[Autowire]`,
`#[AutowireLocator]`, `#[AutowireIterator]`, `#[AsTaggedItem]`, and
`#[AsDecorator]` — so services can be configured without editing `services.yaml`.
- **Native lazy proxies from Symfony 7.1 / PHP 8.4** (PHP >=8.1) — From Symfony 7.1 the container prefers PHP 8.4 native lazy objects for `lazy: true`
services, falling back to `symfony/var-exporter` ghost proxies on earlier PHP.

## Security

- **Inject secrets via env references, never hardcode** — Inject credentials, tokens, and other secrets as `%env(VAR)%` (or Symfony Secrets
`%env(secret:VAR)%`) references resolved at runtime; never hardcode them as literal
service arguments in `services.yaml` or attributes.

## Testing

- Activation and decision behavior are verified in `eval/scenarios/symfony/dependency-injection.yaml`.

## Additional resources

- [references/anti-patterns.md](references/anti-patterns.md)
- [references/core.md](references/core.md)
- [references/decision-engine.md](references/decision-engine.md)
- [references/examples.md](references/examples.md)
- [references/pitfalls.md](references/pitfalls.md)
- [references/recipes.md](references/recipes.md)
- [references/version-differences.md](references/version-differences.md)

## Knowledge graph

**Prerequisites:** [php/typed-properties](../../php/typed-properties/SKILL.md)  
**Related:** [ai-rules/strategy-framework-conventions](../../ai-rules/strategy-framework-conventions/SKILL.md), [laravel/service-container](../../laravel/service-container/SKILL.md), [php/attributes](../../php/attributes/SKILL.md), [symfony/routing](../../symfony/routing/SKILL.md), [symfony/service-container](../../symfony/service-container/SKILL.md)  

<!-- graph-fragment: graph/fragments/symfony/dependency-injection.yaml -->

## Skill contract

**Produces:** `di.services-wired`  
**Requires:** `stack.symfony`  
**Risk:** medium · **Confidence:** 0.92

<!-- contract-fragment: contracts/fragments/symfony/dependency-injection.yaml -->
