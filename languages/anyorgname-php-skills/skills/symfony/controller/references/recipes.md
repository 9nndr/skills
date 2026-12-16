---
parent-skill: controller
purpose: recipes
layer: 2
load-when: Agent follows a step-by-step procedure within the skill
---
<!-- generated: do not edit — source: knowledge/atoms/symfony/controller/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Recipes: Symfony Controllers

## Recipe: Json Create Action

1. Create a `CreateOrderDto` with typed, `readonly` properties and validation
attributes (`#[Assert\NotBlank]`, `#[Assert\Positive]`) for each input field.
   - Verify: The DTO's constraints describe every field the endpoint accepts
2. Add `#[MapRequestPayload] CreateOrderDto $dto` as the action argument so the
resolver deserializes the JSON body and validates it before the method runs.
   - Verify: A malformed or invalid body returns HTTP 422 before any action code executes
3. Pass the validated DTO to a service, then return `$this->json($result,
Response::HTTP_CREATED, [], ['groups' => ['order:read']])`.
   - Verify: A valid request yields HTTP 201 with the created resource scoped by groups

## Recipe: Read With Filters

1. Declare the route `#[Route('/orders/{id}')]` and type-hint the `Order $order`
argument so `EntityValueResolver` loads it (404 automatically if missing).
   - Verify: An unknown id returns HTTP 404 without any lookup code in the action
2. Add `#[MapQueryString] LineItemCriteria $criteria` to type filters/pagination
from the query string, with validation attributes on the criteria object.
   - Verify: Invalid query parameters are rejected before the action queries data
3. Query via a service using the entity and criteria, then return
`$this->json($items, 200, [], ['groups' => ['order:read']])`.
   - Verify: The response is HTTP 200 JSON scoped to the read group
