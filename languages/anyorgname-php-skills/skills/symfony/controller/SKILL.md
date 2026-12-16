---
name: controller
description: >-
  Build Symfony controllers — AbstractController, action methods, argument value resolvers,
  Request/Response, JSON responses, #[MapRequestPayload]/#[MapQueryString], invokable controllers,
  and redirects. Use when the user needs to write a Symfony controller or action method that handles
  an HTTP request and returns a response; the user needs a Symfony controller action to return JSON
  for an API endpoint; the user needs to read the request body or query string in a Symfony
  controller and map it to typed arguments or a DTO. Keywords: controller, symfony, http, request,
  response, value-resolver, map-request-payload, input.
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
    - controller
    - symfony
    - http
    - request
    - response
    - value-resolver
    - map-request-payload
    - input
    - dependency-injection
    - security
    - service
    - validation
  requires:
    - symfony/dependency-injection
  related:
    - symfony/routing
  quality:
    score: 100
    display: 100 / 100
    computed-at: deterministic
  contract:
    contractVersion: 1
    inputs: 1
    outputs: 1
    confidence: 0.9
    risk: medium
    produces:
      - http.controller-actions
    requires:
      - http.api-routes-defined
---

<!-- generated: do not edit — source: knowledge/atoms/symfony/controller/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Symfony Controllers

## When to use

- The user needs to write a Symfony controller or action method that handles an HTTP request and returns a response.
- The user needs a Symfony controller action to return JSON for an API endpoint.
- The user needs to read the request body or query string in a Symfony controller and map it to typed arguments or a DTO.

## When NOT to use

- Do not put reusable domain or business logic inside a controller; controllers should stay thin and delegate to services.
- Do not use a controller for CLI commands, message handlers, or cron jobs that have no HTTP request/response cycle.

## Core guidance

- **Keep controllers thin and delegate to services** — A controller action should read input, call a service, and shape the response —
nothing more. Inject collaborators through the constructor and delegate all
business logic to services.
- **Prefer argument value resolvers over manual Request parsing** — Declare typed action arguments and let value resolvers populate them — entities
via `EntityValueResolver`, bodies via `#[MapRequestPayload]`, query via
`#[MapQueryString]` — instead of pulling values off `$request` by hand.

## Decision Engine

> Walk this section before choosing an implementation path.

```text
How should this controller receive its input and shape its response?
├── A route placeholder identifies a persisted entity: → Let the built-in `EntityValueResolver` map the route parameter to the entity by
type-hinting the argument (add `#[MapEntity]` only to customize the lookup).

├── Action consumes a JSON/form body that maps to a typed DTO: → Bind the body with `#[MapRequestPayload]` on a typed DTO argument (Symfony 6.3+)
so deserialization and validation happen before the action body runs.

├── Action reads filters/pagination from the query string: → Bind the query string with `#[MapQueryString]` on a typed criteria object, or
`#[MapQueryParameter]` for a single scalar (Symfony 6.3+).

└── Input does not map cleanly to a DTO (uploads, headers, mixed): → Type-hint the `Request` argument and read from it directly, then hand-validate;
reserve this for uploads, header inspection, or streaming.

```

**Full engine:** [references/decision-engine.md](references/decision-engine.md) — Decision Tree, Priority Matrix, Decision Table.

## Workflows

### Workflow: Json Create Action

```text
Progress:
- [ ] Create a `CreateOrderDto` with typed, `readonly` properties and validation
attributes (`#[Assert\NotBlank]`, `#[Assert\Positive]`) for each input field
- [ ] Add `#[MapRequestPayload] CreateOrderDto $dto` as the action argument so the
resolver deserializes the JSON body and validates it before the method runs
- [ ] Pass the validated DTO to a service, then return `$this->json($result,
Response::HTTP_CREATED, [], ['groups' => ['order:read']])`
```

1. Create a `CreateOrderDto` with typed, `readonly` properties and validation
attributes (`#[Assert\NotBlank]`, `#[Assert\Positive]`) for each input field.
   - Verify: The DTO's constraints describe every field the endpoint accepts
2. Add `#[MapRequestPayload] CreateOrderDto $dto` as the action argument so the
resolver deserializes the JSON body and validates it before the method runs.
   - Verify: A malformed or invalid body returns HTTP 422 before any action code executes
3. Pass the validated DTO to a service, then return `$this->json($result,
Response::HTTP_CREATED, [], ['groups' => ['order:read']])`.
   - Verify: A valid request yields HTTP 201 with the created resource scoped by groups

### Workflow: Read With Filters

```text
Progress:
- [ ] Declare the route `#[Route('/orders/{id}')]` and type-hint the `Order $order`
argument so `EntityValueResolver` loads it (404 automatically if missing)
- [ ] Add `#[MapQueryString] LineItemCriteria $criteria` to type filters/pagination
from the query string, with validation attributes on the criteria object
- [ ] Query via a service using the entity and criteria, then return
`$this->json($items, 200, [], ['groups' => ['order:read']])`
```

1. Declare the route `#[Route('/orders/{id}')]` and type-hint the `Order $order`
argument so `EntityValueResolver` loads it (404 automatically if missing).
   - Verify: An unknown id returns HTTP 404 without any lookup code in the action
2. Add `#[MapQueryString] LineItemCriteria $criteria` to type filters/pagination
from the query string, with validation attributes on the criteria object.
   - Verify: Invalid query parameters are rejected before the action queries data
3. Query via a service using the entity and criteria, then return
`$this->json($items, 200, [], ['groups' => ['order:read']])`.
   - Verify: The response is HTTP 200 JSON scoped to the read group

## Best practices

- When a controller serves exactly one route, implement `__invoke()` and put the
route attribute on the class or the method, keeping the class focused on one job
- Return `$this->json($data, $status, $headers, $context)` from an
AbstractController for API endpoints; pass serialization groups via `$context`
rather than pre-encoding with `json_encode` and building a Response manually
- After a successful write in a browser flow, return `redirectToRoute()` (302)
instead of rendering the result inline, following the Post/Redirect/Get pattern
- Return the right status for the outcome — 201 for creation, 204 for empty
success, 404 for missing resources (via `createNotFoundException()`), 422 for
validation failures — using `Response::HTTP_*` constants rather than magic ints

## Anti-patterns

| Anti-pattern | Why it fails | Do instead |
| --- | --- | --- |
| Pulling services from the container in the action | Container access hides real dependencies, only works for the limited services<br>exposed to AbstractController, and makes the action harder to test. | Inject the service through the controller constructor (autowired) and reference<br>the promoted property in the action. |
| Mapping the request body straight onto an entity | Binding untrusted input to an entity enables mass-assignment of protected fields,<br>and serializing entities leaks internal relations and lazy-loads unexpectedly. | Map the body onto a dedicated input DTO, validate it, then copy allowed fields to<br>the entity; serialize an output DTO or use serialization groups for responses. |
| Fat controller with business logic | Logic trapped in a controller is coupled to HTTP, cannot be reused by commands or<br>message handlers, and is hard to unit-test without booting the kernel. | Extract the logic into a dedicated service and have the action call it, keeping<br>the controller to input, delegation, and response shaping. |

See [references/anti-patterns.md](references/anti-patterns.md).

## Debugging

1. **Returning a hand-built 404 instead of throwing** — The framework wires 404 behavior to `NotFoundHttpException`; a bare Response
bypasses that pipeline and produces inconsistent error output. Fix: Throw `$this->createNotFoundException('Order not found')` (or let the
`EntityValueResolver` throw it) so the kernel renders the proper error response.
2. **Reading unvalidated input with request get** — `get()` performs no type coercion or validation; casting `(int)` a missing value
yields 0 and hides the error rather than rejecting the request. Fix: Bind the input with `#[MapRequestPayload]`/`#[MapQueryString]` on a validated
DTO, or `#[MapQueryParameter] int $qty` for a single typed scalar.
3. **Returning a non-Response from an action** — The kernel expects a `Response`; a plain value is only accepted when a
view/kernel listener transforms it, which is not configured by default. Fix: Wrap the value in a `Response` — use `$this->json($data)` for arrays or
`new Response($html)` — or register the appropriate view listener explicitly.

## Production checklist

- [ ] Confirm every request body/query is bound through `#[MapRequestPayload]`,
`#[MapQueryString]`, or an explicitly validated DTO — never trusted raw.
- [ ] For JSON responses, confirm serialization groups (or a DTO) scope the exposed
fields so internal/sensitive properties are not leaked in the payload.
- [ ] Confirm collaborators are injected via the constructor and the controller does
not call `$this->get()` / `$this->container` to fetch services at runtime.
- [ ] Confirm each response uses an explicit, correct status (201/204/404/422 as
applicable) via `Response::HTTP_*` constants, not a default 200.
- [ ] Confirm the action only reads input, calls a service, and returns a response,
with no business logic or persistence orchestration inline.

## Version notes

- **Request-mapping attributes since Symfony 6.3** (PHP >=8.1) — `#[MapRequestPayload]`, `#[MapQueryString]`, and `#[MapQueryParameter]` were
introduced in Symfony 6.3 and are available on the 6.4 LTS baseline and 7.x. On
earlier versions, deserialize and validate the request manually in the action.

## Security

- **Validate all HTTP input at the controller boundary** — Treat every request body, query parameter, header, and uploaded file as
untrusted: bind it to a validated DTO (`#[MapRequestPayload]`/`#[MapQueryString]`)
and never map raw input onto entities or pass it unchecked to queries.

## Testing

- Activation and decision behavior are verified in `eval/scenarios/symfony/controller.yaml`.

## Additional resources

- [references/anti-patterns.md](references/anti-patterns.md)
- [references/core.md](references/core.md)
- [references/decision-engine.md](references/decision-engine.md)
- [references/examples.md](references/examples.md)
- [references/pitfalls.md](references/pitfalls.md)
- [references/recipes.md](references/recipes.md)
- [references/version-differences.md](references/version-differences.md)

## Knowledge graph

**Prerequisites:** [symfony/dependency-injection](../../symfony/dependency-injection/SKILL.md)  
**Related:** [symfony/routing](../../symfony/routing/SKILL.md)  

<!-- graph-fragment: graph/fragments/symfony/controller.yaml -->

## Skill contract

**Produces:** `http.controller-actions`  
**Requires:** `http.api-routes-defined`  
**Risk:** medium · **Confidence:** 0.9

<!-- contract-fragment: contracts/fragments/symfony/controller.yaml -->
