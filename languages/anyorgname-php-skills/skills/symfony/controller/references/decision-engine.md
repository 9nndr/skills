---
parent-skill: controller
purpose: decision-engine
layer: 1
load-when: Agent must choose between implementation approaches
---
<!-- generated: do not edit — source: knowledge/atoms/symfony/controller/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Decision Engine: Symfony Controllers

> Walk this engine before choosing an implementation path.

## Decision Tree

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

## Priority Matrix

| Rank | Option | Choose when | Avoid when |
| --- | --- | --- | --- |
| 1 | Extend AbstractController with typed action arguments | Standard web/API action that benefits from helpers like `json()`,<br>`render()`, `redirectToRoute()`, and value-resolved arguments. | You need a framework-agnostic class or full control over every dependency<br>with no base-class helpers. |
| 2 | Invokable controller with a single `__invoke()` action | The controller has exactly one responsibility (one route), keeping the class<br>small and its dependencies focused. | Several related actions share dependencies and belong together for cohesion. |
| 3 | Plain class controller not extending AbstractController | You want zero base-class coupling and inject every collaborator explicitly,<br>building `Response`/`JsonResponse` yourself. | You would end up re-implementing `json()`, `render()`, or `redirectToRoute()`<br>that AbstractController already provides. |

## Decision Table

| Condition | Action | Verify |
| --- | --- | --- |
| A route placeholder (e.g. `{id}`) identifies a Doctrine entity the action needs. | Type-hint the entity argument so `EntityValueResolver` loads it by the matching<br>route parameter; add `#[MapEntity(mapping: [...])]` only for non-id lookups. | A valid id yields the entity; an unknown id returns HTTP 404 without action code. |
| The action serves an API endpoint and must return structured data. | Return `$this->json($data, $status)` from an AbstractController; it serializes<br>with the Serializer (or `json_encode` fallback) and sets the content type. | The response is `application/json` with the expected status and body shape. |
| A JSON or form body maps to a typed DTO that must be validated before use. | Add `#[MapRequestPayload] CreateOrderDto $dto` as an action argument so the<br>resolver deserializes and validates it, throwing 422 on constraint failures. | Invalid payloads return HTTP 422 with violations; the action never sees an<br>invalid DTO. |
| Filters or pagination arrive as query parameters and should be typed. | Bind them with `#[MapQueryString] SearchCriteria $criteria` (whole query as an<br>object) or `#[MapQueryParameter] int $page` for a single scalar. | Query parameters are typed and validated; missing/invalid values are rejected<br>or defaulted per the object's constraints. |
| A form/write action succeeds and the browser should not resubmit on refresh. | Return `$this->redirectToRoute('route_name', $params)` to issue a 302 (POST/<br>Redirect/GET), never a re-render of the form response. | The response is a 302 to the target route; refreshing the destination does not<br>repeat the write. |
