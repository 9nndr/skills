---
parent-skill: hexagonal
purpose: examples
layer: 2
load-when: Agent needs a concrete, contrastive code example
---
<!-- generated: do not edit — source: knowledge/atoms/architecture/hexagonal/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Canonical Example: A framework-agnostic core behind a driven port

_The core places an order through a port it owns; an adapter supplies persistence, and the direction of dependency points inward._

## GOOD

```php version=8.2
// Domain core — depends on nothing outward.
interface OrderRepository
{
    public function save(Order $order): void;
}

final class PlaceOrder
{
    public function __construct(private OrderRepository $orders) {}

    public function handle(Order $order): void
    {
        $order->confirm();
        $this->orders->save($order);
    }
}

// Infrastructure adapter — depends on the core's port.
final class EloquentOrderRepository implements OrderRepository
{
    public function save(Order $order): void
    {
        OrderRow::updateOrCreate(
            ['id' => $order->id()],
            ['status' => $order->status()->value],
        );
    }
}
```

## Edge Cases

### An in-memory adapter for tests

_When: A unit test drives the same core with no database_

```php version=8.2
final class InMemoryOrderRepository implements OrderRepository
{
    /** @var array<string, Order> */
    public array $saved = [];

    public function save(Order $order): void
    {
        $this->saved[$order->id()] = $order;
    }
}
```

## BAD

```php version=8.2
final class PlaceOrder
{
    public function handle(array $request): void
    {
        $order = OrderRow::create($request); // ORM model reached from the core
        $order->status = 'confirmed';        // domain rule leaks into a data row
        $order->save();                      // core now depends on the database
    }
}
```

## WHY

The good version keeps `PlaceOrder` dependent only on the `OrderRepository` port it owns, so
the same core runs against Eloquent in production and an in-memory fake in tests. The wrong
version reaches for the ORM model directly, reversing the dependency direction: the domain
rule (confirming an order) now lives on a database row and cannot be tested without a schema.
