---
parent-skill: dependency-injection
purpose: decision-engine
layer: 1
load-when: Agent must choose between implementation approaches
---
<!-- generated: do not edit — source: knowledge/atoms/symfony/dependency-injection/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Decision Engine: Symfony Dependency Injection

> Walk this engine before choosing an implementation path.

## Decision Tree

```text
How should this service be wired into the container?
├── Plain public constructor, deps resolvable by type: → autowire — rely on autowiring/autoconfiguration, no explicit definition
├── Needs a scalar, a specific service, or an env value: → explicit definition — bind the argument with
├── Construction needs logic or another object builds it: → factory — configure a factory service or static factory method
└── Many implementations of one contract to collect: → tagged services — collect via
```

## Priority Matrix

| Rank | Option | Choose when | Avoid when |
| --- | --- | --- | --- |
| 1 | Autowiring + autoconfiguration | Constructor dependencies are services resolvable by type; no scalars or ambiguity. | Arguments are scalars, env values, or an interface has multiple implementations. |
| 2 | #[Autowire] per-argument override | A single argument needs a scalar, env value, or a specific service, but the rest autowires. | The whole service needs bespoke construction logic, which belongs in a factory. |
| 3 | Factory service or method | Construction is multi-step, conditional, or delegated to another object. | A plain constructor with autowired arguments would suffice. |
| 4 | Custom compiler pass | You must inspect or mutate many definitions at compile time beyond what attributes allow. | Tagged-service attributes (#[AutowireIterator]/#[AsTaggedItem]) already cover the need. |

## Decision Table

| Condition | Action | Verify |
| --- | --- | --- |
| You must add behavior around an existing service without changing its consumers. | Register a decorator with `#[AsDecorator(DecoratedService::class)]` and inject the<br>inner service via `#[AutowireDecorated]`. | Consumers of the interface transparently receive the decorated service. |
| A service is costly to build but used on only a few request paths. | Mark it `lazy: true` (or `#[Autowire(lazy: true)]`) so the container returns a proxy<br>and instantiates it on first use. | Profiling shows the service is not constructed on paths that never call it. |
| An interface has multiple services and autowiring reports ambiguous candidates. | Alias the default implementation, or target one with `#[Autowire(service: ...)]`<br>or a named autowiring alias. | Autowiring resolves without a "multiple candidate services" error. |
| A constructor argument is a scalar such as an API key, flag, or timeout. | Bind it via `#[Autowire('%env(VAR)%')]` or a `_defaults.bind` entry keyed by the<br>argument name; do not add a full service definition. | `debug:container` shows the scalar injected and env-resolved at runtime. |
| Consumer needs every implementation of an interface, extensible without edits. | Autoconfigure the tag via `_instanceof` and inject with<br>`#[AutowireIterator]` (eager) or `#[AutowireLocator]` (lazy). | A newly added implementation appears in the collection with no consumer change. |
