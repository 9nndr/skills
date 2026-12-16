---
parent-skill: rest-design
purpose: examples
layer: 2
load-when: Agent needs a concrete, contrastive code example
---
<!-- generated: do not edit — source: knowledge/atoms/api/rest-design/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Canonical Example: A resource endpoint with correct verbs, codes, and a DTO

_A create-order endpoint using POST, 201 + Location, validation, and a response DTO._

## GOOD

```php version=8.1
// POST /v1/orders
public function store(CreateOrderRequest $req): JsonResponse
{
    $data = $req->validated();                 // validate at the boundary
    $order = $this->orders->create($data);
    return (new JsonResponse(
        OrderResource::from($order),           // DTO, not the entity
        201                                    // Created
    ))->header('Location', "/v1/orders/{$order->id}");
}
```

## BAD

```php version=8.1
// GET /v1/createOrder  — verb in URL, and a GET that mutates
public function createOrder(): JsonResponse
{
    $order = Order::create($_GET);             // no validation
    // always 200, even on failure; serializes the raw entity
    return new JsonResponse($order, 200);
}
```

## WHY

The good version models a resource with POST, returns 201 with a Location header,
validates input, and serializes a DTO. The wrong version encodes the action as a
verb in the URL, mutates on GET, skips validation, always returns 200, and leaks
the raw entity — every REST contract broken at once.
