---
parent-skill: orm-basics
purpose: examples
layer: 2
load-when: Agent needs a concrete, contrastive code example
---
<!-- generated: do not edit — source: knowledge/atoms/doctrine/orm-basics/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Canonical Example: Persist a new entity with a single flush in a service

_A service creates an order, schedules it with persist(), and commits with one flush._

## GOOD

```php version=8.1
final class PlaceOrder
{
    public function __construct(private EntityManagerInterface $em) {}

    public function __invoke(string $sku, int $qty): Order
    {
        $order = new Order($sku, $qty);
        $this->em->persist($order); // schedules the INSERT
        $this->em->flush();         // one transaction; populates $order id
        return $order;
    }
}
```

## BAD

```php version=8.1
final class PlaceOrder
{
    public function __construct(private EntityManagerInterface $em) {}

    public function __invoke(string $sku, int $qty): Order
    {
        $order = new Order($sku, $qty);
        $this->em->persist($order);
        // no flush() — the request ends and nothing is written
        return $order; // $order->getId() is still null
    }
}
```

## WHY

persist() only registers the new entity with the unit of work; the row and the
generated id appear only after flush() runs the transaction. Omitting flush()
silently discards the write, and getId() stays null.
