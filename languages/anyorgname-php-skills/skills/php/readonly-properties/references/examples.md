---
parent-skill: readonly-properties
purpose: examples
layer: 2
load-when: Agent needs a concrete, contrastive code example
---
<!-- generated: do not edit — source: knowledge/atoms/php/readonly-properties/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Canonical Example: Immutable value object with readonly and withX()

_A money value object must be immutable, exposing a copy-on-change API._

## GOOD

```php version=8.1
final class Money
{
    public function __construct(
        public readonly int $amount,
        public readonly string $currency,
    ) {}

    public function withAmount(int $amount): self
    {
        return new self($amount, $this->currency); // new instance, not mutation
    }
}

$a = new Money(100, 'USD');
$b = $a->withAmount(250); // $a is unchanged
```

## Edge Cases

### Whole-class immutability with a readonly class

_When: Every property should be immutable and you target PHP 8.2+_

```php version=8.2
final readonly class Money
{
    public function __construct(
        public int $amount,
        public string $currency,
    ) {}
}
```

## BAD

```php version=8.1
$a = new Money(100, 'USD');
// Error: Cannot modify readonly property Money::$amount
$a->amount = 250;
```

## WHY

A readonly property may be written only once, from inside the declaring class, so
an external `$a->amount = 250` throws. Derived state comes from `withAmount()`,
which returns a new immutable instance instead of mutating the original.
