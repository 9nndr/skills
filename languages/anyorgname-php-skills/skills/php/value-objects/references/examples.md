---
parent-skill: value-objects
purpose: examples
layer: 2
load-when: Agent needs a concrete, contrastive code example
---
<!-- generated: do not edit — source: knowledge/atoms/php/value-objects/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Canonical Example: An immutable Money value object

_Money must be immutable, validated on creation, integer-backed, and compared by value._

## GOOD

```php version=8.2
final readonly class Money
{
    public function __construct(
        public int $amountCents,
        public string $currency,
    ) {
        if ($amountCents < 0) {
            throw new InvalidArgumentException('Amount cannot be negative');
        }
        if (strlen($currency) !== 3) {
            throw new InvalidArgumentException('Currency must be an ISO 4217 code');
        }
    }

    public function add(self $other): self
    {
        if ($this->currency !== $other->currency) {
            throw new InvalidArgumentException('Currency mismatch');
        }
        return new self($this->amountCents + $other->amountCents, $this->currency);
    }

    public function equals(self $other): bool
    {
        return $this->amountCents === $other->amountCents
            && $this->currency === $other->currency;
    }
}
```

## Edge Cases

### PHP 8.1 without a readonly class

_When: Target runtime is PHP 8.1, which lacks readonly classes_

```php version=8.1
final class Money
{
    public function __construct(
        public readonly int $amountCents,
        public readonly string $currency,
    ) {}
}
```

## BAD

```php version=8.2
class Money
{
    public float $amount;      // float loses cents to rounding
    public string $currency;

    public function setAmount(float $amount): void
    {
        $this->amount = $amount; // mutable — value can change under callers
    }
}
// $a === $b compares identity, so equal amounts look unequal
```

## WHY

The good version is immutable (readonly), validates its invariants in the constructor,
stores integer minor units to avoid float drift, changes via a new instance (`add`),
and compares by value with `equals`. The wrong version is mutable, float-backed, and
relies on `===`, so equal amounts compare as different and values can silently change.
