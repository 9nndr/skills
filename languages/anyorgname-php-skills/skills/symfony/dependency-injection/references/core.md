---
parent-skill: dependency-injection
purpose: core
layer: 2
load-when: Agent needs the mental model and key abstractions
---
<!-- generated: do not edit — source: knowledge/atoms/symfony/dependency-injection/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Core guidance: Symfony Dependency Injection

## Use the Autowire attribute for per-argument targeting

When one constructor argument needs a specific service, parameter, or environment
value, annotate that parameter with `#[Autowire(...)]` instead of writing a full
service definition for the whole class.

**Why:** `#[Autowire]` scopes the override to a single argument and keeps it next to the code,
so the rest of the constructor still resolves automatically.

## Bind scalars globally with bind, not per-service arguments

Bind recurring scalar arguments (an API key, a boolean flag) once under
`services._defaults.bind` keyed by `string $argName`, rather than repeating an
`arguments:` block on every service that needs the value.

**Why:** A single `bind` entry keeps the scalar defined in one place and lets autowiring
inject it by name, avoiding drift across many service definitions.

## Use a factory when construction is non-trivial

Configure a `factory:` when a service is built by another object or static method,
chosen at runtime, or needs logic that a constructor cannot express; reserve plain
autowiring for services with a simple public constructor.

**Why:** A factory keeps conditional or multi-step construction out of the consumer and lets
the container still manage the resulting service as a singleton.

## Mark expensive rarely-used services lazy

Add `lazy: true` (or `#[Autowire(lazy: true)]`) to a service that is costly to build
but seldom called on a given request, so the container returns a proxy and defers
instantiation until first use.

**Why:** Lazy proxies cut boot cost for heavy dependencies that most code paths never touch,
without changing the consumer's type hints.

## Inject tagged services as an iterator or locator

Collect all implementations of a contract with `#[AutowireIterator]` (eager) or
`#[AutowireLocator]` (lazy) instead of listing each service by hand; use
`#[AsTaggedItem]` to control priority or a lookup key.

**Why:** Tag-based collection makes the strategy set open for extension: adding a new tagged
service registers it automatically, with no edit to the consumer.
