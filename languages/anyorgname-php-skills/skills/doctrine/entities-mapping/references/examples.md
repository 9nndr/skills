---
parent-skill: entities-mapping
purpose: examples
layer: 2
load-when: Agent needs a concrete, contrastive code example
---
<!-- generated: do not edit — source: knowledge/atoms/doctrine/entities-mapping/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Canonical Example: Map an entity with attributes, explicit id, and immutable datetime

_An Order entity mapped with PHP 8 attributes, an explicit id strategy, and datetime_immutable._

## GOOD

```php version=8.1
#[ORM\Entity]
#[ORM\Table(name: 'orders')]
class Order
{
    #[ORM\Id]
    #[ORM\GeneratedValue(strategy: 'IDENTITY')]
    #[ORM\Column(type: 'integer')]
    private ?int $id = null;

    #[ORM\Column(type: 'string', length: 32)]
    private string $sku;

    #[ORM\Column(type: 'datetime_immutable')]
    private \DateTimeImmutable $placedAt;
}
```

## BAD

```php version=8.1
/** @ORM\Entity */          // annotation driver removed in ORM 3
class Order
{
    // no #[ORM\Id] — MappingException at boot
    #[ORM\Column(type: 'string')]        // silent VARCHAR(255)
    public string $sku;

    #[ORM\Column(type: 'datetime')]      // mutable DateTime slips past dirty checking
    public \DateTime $placedAt;
}
```

## WHY

The good mapping uses attributes (loaded by ORM 3), declares an explicit id and
strategy, bounds the string length, and uses datetime_immutable so changes are
detectable. The wrong version relies on the removed annotation driver, omits the
id (MappingException), defaults to VARCHAR(255), and uses a mutable DateTime that
breaks change tracking.
