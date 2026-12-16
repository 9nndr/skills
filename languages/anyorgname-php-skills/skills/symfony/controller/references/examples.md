---
parent-skill: controller
purpose: examples
layer: 2
load-when: Agent needs a concrete, contrastive code example
---
<!-- generated: do not edit — source: knowledge/atoms/symfony/controller/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Canonical Example: Thin JSON action with a mapped, validated payload

_An API endpoint creates an order from a JSON body and returns the created
resource; input must be validated and the controller must stay thin._

## GOOD

```php version=8.2
final class CreateOrderController extends AbstractController
{
    public function __construct(private readonly OrderCreator $creator) {}

    #[Route('/api/orders', methods: ['POST'])]
    public function __invoke(#[MapRequestPayload] CreateOrderDto $dto): JsonResponse
    {
        $order = $this->creator->create($dto);

        return $this->json($order, Response::HTTP_CREATED, [], ['groups' => ['order:read']]);
    }
}
```

## Edge Cases

### Read action with an entity resolver and query filters

_When: The action loads one entity and reads pagination from the query string_

```php version=8.2
#[Route('/api/orders/{id}', methods: ['GET'])]
public function show(
    Order $order,
    #[MapQueryString] OrderLineCriteria $criteria,
): JsonResponse {
    return $this->json($order->lines($criteria), 200, [], ['groups' => ['order:read']]);
}
```

### Redirect after a browser form submit

_When: A non-API write should follow Post/Redirect/Get_

```php version=8.2
$this->creator->create($dto);

return $this->redirectToRoute('order_show', ['id' => $order->getId()]);
```

## BAD

```php version=8.2
final class CreateOrderController extends AbstractController
{
    #[Route('/api/orders', methods: ['POST'])]
    public function __invoke(Request $request): Response
    {
        // untyped, unvalidated input mapped straight onto an entity
        $data = json_decode($request->getContent(), true);
        $order = new Order();
        $order->setQty((int) $data['qty']);          // 0 if missing, no validation
        $this->getDoctrine()->getManager()->persist($order); // logic in controller
        $this->getDoctrine()->getManager()->flush();

        return new Response(json_encode($order));    // wrong content type, leaks entity
    }
}
```

## WHY

The good version stays thin: a value resolver validates the body into a DTO
(422 on bad input), the controller delegates to a service, and `json()` serializes
with groups and the correct 201 status. The wrong version parses untyped input,
performs mass assignment onto an entity, embeds persistence logic, and returns a
mis-typed, leaky response.
