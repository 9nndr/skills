---
parent-skill: service-layer
purpose: recipes
layer: 2
load-when: Agent follows a step-by-step procedure within the skill
---
<!-- generated: do not edit — source: knowledge/atoms/architecture/service-layer/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Recipes: Service Layer (Application Services)

## Recipe: Build Service

1. Create one application service for the use case with a plain input, e.g.
`final class PlaceOrder` whose `execute(PlaceOrderInput $input): OrderPlaced` names the operation.
   - Verify: The service takes a plain input object and no framework request
2. In `execute()`, open a transaction, load aggregates from injected repositories, call their
behavior, persist them, then commit — rolling back on any failure.
   - Verify: The whole use case commits atomically, and a thrown exception rolls it back
3. Have the controller map the request to the input DTO, call the service, and turn its result into
a response — with no business logic of its own.
   - Verify: The controller only translates request to input and result to response
