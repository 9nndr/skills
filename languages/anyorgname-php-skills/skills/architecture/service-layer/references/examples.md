---
parent-skill: service-layer
purpose: examples
layer: 2
load-when: Agent needs a concrete, contrastive code example
---
<!-- generated: do not edit — source: knowledge/atoms/architecture/service-layer/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Canonical Example: A thin application service owning the transaction

_Placing an order is one use case; the service orchestrates domain objects and repositories inside a single transaction and returns a plain result._

## GOOD

```php version=8.2
final readonly class PlaceOrderInput
{
    public function __construct(public string $customerId, public array $lines) {}
}

final readonly class OrderPlaced
{
    public function __construct(public string $orderId) {}
}

final class PlaceOrder
{
    public function __construct(
        private OrderRepository $orders,
        private TransactionManager $tx,
    ) {}

    public function execute(PlaceOrderInput $input): OrderPlaced
    {
        return $this->tx->run(function () use ($input): OrderPlaced {
            $order = Order::place(new CustomerId($input->customerId), $input->lines);
            $this->orders->add($order);            // domain rules live on Order
            return new OrderPlaced((string) $order->id());
        });
    }
}
```

## Edge Cases

### A thin controller calling the service

_When: An HTTP endpoint drives the same use case_

```php version=8.2
final class PlaceOrderController
{
    public function __construct(private PlaceOrder $placeOrder) {}

    public function __invoke(Request $request): JsonResponse
    {
        $result = $this->placeOrder->execute(
            new PlaceOrderInput($request->string('customer_id'), $request->array('lines')),
        );
        return new JsonResponse(['order_id' => $result->orderId], 201);
    }
}
```

## BAD

```php version=8.2
final class OrderController
{
    public function store(Request $request): JsonResponse
    {
        DB::beginTransaction();                 // transaction and rules in the controller
        $order = new OrderRow();
        $order->customer_id = $request->input('customer_id');
        $order->total = collect($request->input('lines'))->sum('price'); // domain rule inline
        $order->save();
        DB::commit();
        return new JsonResponse($order, 201);   // ORM entity returned to the view
    }
}
```

## WHY

The good version puts the use case in a `PlaceOrder` service that owns the transaction, delegates
rules to the `Order` aggregate, depends on interfaces, and returns a plain result, so it runs the
same from HTTP, CLI, or a worker. The wrong version scatters the transaction and business rules
across the controller and hands back a live ORM entity, coupling delivery, domain, and persistence.
