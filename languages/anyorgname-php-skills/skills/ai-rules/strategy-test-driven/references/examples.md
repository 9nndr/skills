---
parent-skill: strategy-test-driven
purpose: examples
layer: 2
load-when: Agent needs a concrete, contrastive code example
---
<!-- generated: do not edit — source: knowledge/atoms/ai-rules/strategy-test-driven/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Canonical Example: Add behavior with a failing test, not a green-only test

_The task is to add a discount rule so orders over 100 get 10 percent off. The
project uses PHPUnit and already has a green suite._

## GOOD

```php version=8.2
// 1) Write the test first and watch it fail (method does not exist yet).
public function testTenPercentOffOverHundred(): void
{
    $this->assertSame(90.0, (new Cart())->total(100.0));
    $this->assertSame(180.0, (new Cart())->total(200.0));
}
// 2) Then implement the smallest code that makes it green.
public function total(float $subtotal): float
{
    return $subtotal > 100.0 ? $subtotal * 0.9 : $subtotal;
}
```

## BAD

```php version=8.2
// Implementation written first, then a test that just snapshots whatever the
// code returns — it was never red, so it proves nothing about correctness.
public function total(float $subtotal): float
{
    return $subtotal * 0.9; // bug: always discounts, even under 100
}
public function testTotal(): void
{
    $this->assertSame(90.0, (new Cart())->total(100.0)); // green, hides the bug
}
```

## WHY

The disciplined version writes the failing test first, so it exercises the real
behavior and would catch the always-discount bug. The wrong version writes the
code first and snapshots its output, so the test is green from birth and cements
the bug as the expectation instead of catching it.
