---
parent-skill: pest-basics
purpose: examples
layer: 2
load-when: Agent needs a concrete, contrastive code example
---
<!-- generated: do not edit — source: knowledge/atoms/testing/pest-basics/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Canonical Example: A concise Pest test versus verbose PHPUnit

_The same order-total assertion, written idiomatically in Pest versus a full PHPUnit class._

## GOOD

```php version=8.3
it('sums the order total', function () {
    $order = new Order([10, 5, 5]);

    expect($order->total())->toBe(20);
});
```

## Edge Cases

### Parametrize with a dataset instead of copies

_When: The same body must run over several inputs_

```php version=8.3
it('sums items', function (array $items, int $total) {
    expect((new Order($items))->total())->toBe($total);
})->with([
    [[10, 5, 5], 20],
    [[1, 1], 2],
]);
```

### Higher-order one-liner

_When: The test asserts on a single subject only_

```php version=8.3
test('empty order totals zero')
    ->expect(fn () => (new Order([]))->total())
    ->toBe(0);
```

## BAD

```php version=8.3
// Verbose: a whole class + $this->assert* for one behavior
final class OrderTest extends TestCase
{
    public function test_sums_the_order_total(): void
    {
        $order = new Order([10, 5, 5]);
        $this->assertSame(20, $order->total());
    }
}
```

## WHY

The Pest version drops the class, the visibility keyword, and `$this`, expressing
the behavior as one readable sentence with `expect()`. The PHPUnit form is correct
but carries boilerplate Pest removes, and datasets or higher-order tests shrink it
further without losing per-case reporting.
