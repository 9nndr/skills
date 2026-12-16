---
parent-skill: dependency-inversion
purpose: pitfalls
layer: 2
load-when: Agent hits a subtle bug or unexpected behavior
---
<!-- generated: do not edit — source: knowledge/atoms/architecture/dependency-inversion/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Pitfalls: Dependency Inversion Principle

## An interface shaped around one implementation

Designing the interface around the quirks of one implementation (Redis-specific methods on a
cache abstraction) leaks that detail to every consumer.

**Why:** If the abstraction mirrors one backend's API, swapping backends is impossible without
changing the interface and every caller, so the abstraction buys nothing.

**Fix:** Define the interface from the consumer's need in neutral terms, and hide backend-specific
behavior inside the implementation.

## Newing up a concrete dependency inside the class

Calling `new ConcreteMailer()` inside a class hardwires that implementation and defeats the
inversion the interface was meant to provide.

**Why:** A hidden `new` inside the class means callers cannot substitute a different implementation
or a fake, so the dependency is effectively frozen.

**Fix:** Accept the dependency as a constructor parameter typed to its interface, and let the
composition root pass in the concrete instance.

## Pulling dependencies from a global container

Reaching into a static container (`app(Mailer::class)`) from inside a class hides its real
dependencies and re-introduces global coupling.

**Why:** Service-locator calls make dependencies invisible in the constructor signature, so the
class is hard to test and its true collaborators are undiscoverable.

**Fix:** Inject the dependencies you need as explicit constructor parameters and let the container
resolve them at the composition root only.
