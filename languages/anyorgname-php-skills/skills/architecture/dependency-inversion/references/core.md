---
parent-skill: dependency-inversion
purpose: core
layer: 2
load-when: Agent needs the mental model and key abstractions
---
<!-- generated: do not edit — source: knowledge/atoms/architecture/dependency-inversion/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Core guidance: Dependency Inversion Principle

## Inject dependencies through the constructor

Receive every collaborator as a constructor parameter typed to its interface rather than
calling `new` on a concrete class inside a method.

**Why:** Constructor injection makes a class's needs explicit and lets the composition root decide
which implementation to supply, keeping the class ignorant of construction.

## Keep inverted interfaces narrow and role-based

Shape each abstraction around the role the consumer needs (e.g. `Clock`, `Mailer`), keeping
it to the few methods that consumer actually calls.

**Why:** A narrow, role-based interface is easy to implement and to fake, and it avoids forcing
consumers to depend on methods they never use.

## Bind abstractions to implementations at one root

Map each interface to its concrete implementation in a single composition root (a service
provider or container config), never scattered across the codebase.

**Why:** One wiring location makes the object graph and every implementation choice visible in one
place, so swapping an implementation is a one-line change.
