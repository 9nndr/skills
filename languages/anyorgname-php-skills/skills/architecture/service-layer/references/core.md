---
parent-skill: service-layer
purpose: core
layer: 2
load-when: Agent needs the mental model and key abstractions
---
<!-- generated: do not edit — source: knowledge/atoms/architecture/service-layer/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Core guidance: Service Layer (Application Services)

## Take plain input and return plain output

Have the service accept a plain input object or scalars and return a plain result, not the
framework request or an ORM entity, so it stays independent of the delivery mechanism.

**Why:** A service with framework-free inputs and outputs can be driven from HTTP, CLI, or a queue
worker unchanged, and its contract is easy to test.

## Depend on repository and gateway interfaces

Inject repositories and external gateways into the service as interfaces, so the use case is
wired to abstractions and can be tested with fakes.

**Why:** Depending on interfaces keeps the service free of concrete infrastructure and lets tests drive
a use case with in-memory doubles.

## Keep services thin and delegate to the domain

Let the service coordinate — load aggregates, call their behavior, save them — and push the
actual rules down into the domain objects it uses.

**Why:** A thin service that delegates keeps business rules in a rich domain model and avoids the
procedural transaction-script style where logic accretes in the service.
