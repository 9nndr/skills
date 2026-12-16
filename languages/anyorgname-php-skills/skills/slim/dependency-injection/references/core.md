---
parent-skill: dependency-injection
purpose: core
layer: 2
load-when: Agent needs the mental model and key abstractions
---
<!-- generated: do not edit — source: knowledge/atoms/slim/dependency-injection/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Core guidance: Slim Dependency Injection

## Use autowiring for simple deps, factories for configured ones

Let the container autowire classes whose dependencies are other typed classes, and write a factory definition (closure receiving the container) only when a service needs configuration or a chosen implementation.

**Why:** Autowiring keeps boilerplate low, while factories handle the cases autowiring cannot infer.

## Inject through the constructor, not the container

Declare each dependency as a constructor parameter and let the container supply it, rather than storing the container and calling `$c->get(...)` inside methods.

**Why:** Constructor injection makes dependencies explicit and testable; holding the container hides them (service locator).

## Bind interfaces to implementations

Register a definition mapping each interface to a concrete class so controllers can type-hint the interface and receive the bound implementation.

**Why:** Depending on interfaces keeps handlers decoupled from concrete classes and makes swapping or mocking easy.

## Reference controllers by class name

Register routes with a `Controller::class` (invokable, or `[Controller::class, 'method']`) so the container instantiates the controller with its dependencies.

**Why:** Class-name references let the container inject dependencies, keeping route definitions thin and testable.
