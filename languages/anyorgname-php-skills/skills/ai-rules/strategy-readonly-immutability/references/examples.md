---
parent-skill: strategy-readonly-immutability
purpose: examples
layer: 2
load-when: Agent needs a concrete, contrastive code example
---
<!-- generated: do not edit — source: knowledge/atoms/ai-rules/strategy-readonly-immutability/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Canonical Example: A readonly value with a with-copy, not a mutable setter

_A Money value object needs to support adding an amount. The task is to model it so
it is safe to share across callers._

## GOOD

```php version=8.2
// Immutable: readonly fields set once; add() returns a new instance, so any
// holder of the original keeps its value unchanged.
final class Money
{
    public function __construct(
        public readonly int $cents,
        public readonly string $currency,
    ) {}

    public function add(int $cents): self
    {
        return new self($this->cents + $cents, $this->currency);
    }
}
```

## BAD

```php version=8.2
// Mutable: a public field and a setter mutate in place. If two callers share the
// same Money, one calling add() silently changes the other's value.
final class Money
{
    public int $cents;
    public string $currency;
    public function add(int $cents): void { $this->cents += $cents; }
}
```

## WHY

The immutable version uses readonly fields and returns a new Money from add(), so
shared references are never mutated out from under a holder. The mutable version
exposes a public field and an in-place setter, so sharing one instance lets one
caller corrupt another's value — the aliasing bug immutability is designed to
prevent.
