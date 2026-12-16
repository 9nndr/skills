---
parent-skill: associations
purpose: examples
layer: 2
load-when: Agent needs a concrete, contrastive code example
---
<!-- generated: do not edit — source: knowledge/atoms/doctrine/associations/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Canonical Example: OneToMany with correct owning side and a fetch join to avoid N+1

_An Order has many Items; the owning side holds the FK and the list query fetch-joins items._

## GOOD

```php version=8.1
#[ORM\Entity]
class Order
{
    #[ORM\OneToMany(mappedBy: 'order', targetEntity: Item::class, cascade: ['persist'])]
    private Collection $items;

    public function __construct() { $this->items = new ArrayCollection(); }

    public function addItem(Item $item): void
    {
        if (!$this->items->contains($item)) {
            $this->items->add($item);
            $item->setOrder($this); // keep the owning side in sync
        }
    }
}

// list query loads orders + items in ONE query
$orders = $em->createQueryBuilder()
    ->select('o', 'i')->from(Order::class, 'o')
    ->leftJoin('o.items', 'i')
    ->getQuery()->getResult();
```

## BAD

```php version=8.1
#[ORM\Entity]
class Order
{
    #[ORM\OneToMany(mappedBy: 'order', targetEntity: Item::class, fetch: 'EAGER')]
    private array $items = []; // wrong type: must be a Collection
}

// N+1: one query for orders, then one per order for its items
foreach ($em->getRepository(Order::class)->findAll() as $order) {
    foreach ($order->getItems() as $item) { /* lazy load per order */ }
}
```

## WHY

The good version keeps the association LAZY, fetch-joins items only in the query
that needs them (one query), and syncs the owning side via addItem(). The wrong
version types the collection as an array (breaking hydration), marks it EAGER, and
still iterates in a way that triggers the N+1 problem.
