---
parent-skill: controllers
purpose: core
layer: 2
load-when: Agent needs the mental model and key abstractions
---
<!-- generated: do not edit — source: knowledge/atoms/cakephp/controllers/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Core guidance: CakePHP Controllers

## Use a component only for controller-layer concerns

Reach for a component when logic needs the request, response, or controller
lifecycle (flash, auth, pagination); for pure domain logic, use a plain service
class instead.

**Why:** Components are coupled to the controller lifecycle, so putting domain logic in them
makes it untestable outside a request; services stay framework-agnostic.

## Persist input only through marshalling and save

Turn request data into entities with `newEntity()`/`patchEntity()` and persist with
`save()`, checking the entity's errors, rather than assigning request fields onto
entities by hand.

**Why:** Marshalling runs the Table's validation and respects field accessibility, so only
valid, allowed data reaches the database.

## Return a Response object instead of exiting

Return the result of `$this->redirect(...)`, `$this->response->withType(...)`, or a
rendered view from the action; never call `exit`/`die` or echo output directly.

**Why:** Returning a Response lets middleware post-process the result and keeps the action
testable, whereas exiting bypasses the response pipeline and error handling.
