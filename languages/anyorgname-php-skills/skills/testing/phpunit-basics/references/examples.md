---
parent-skill: phpunit-basics
purpose: examples
layer: 2
load-when: Agent needs a concrete, contrastive code example
---
<!-- generated: do not edit — source: knowledge/atoms/testing/phpunit-basics/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Canonical Example: A focused PHPUnit test with a static data provider

_Testing an order total across several inputs with a modern attribute-based data provider._

## GOOD

```php version=8.2
final class OrderTest extends TestCase
{
    #[Test]
    #[DataProvider('totals')]
    public function it_sums_the_order_total(array $items, int $expected): void
    {
        self::assertSame($expected, (new Order($items))->total());
    }

    public static function totals(): array
    {
        return [
            'two items'  => [[10, 5], 15],
            'empty cart' => [[], 0],
        ];
    }
}
```

## Edge Cases

### Asserting an expected exception

_When: The behavior under test should throw_

```php version=8.2
#[Test]
public function it_rejects_a_negative_price(): void
{
    $this->expectException(InvalidArgumentException::class);
    new Order([-1]);
}
```

### PHP 8.1 annotation fallback

_When: A codebase still uses docblock metadata_

```php version=8.1
/**
 * @test
 * @dataProvider totals
 */
public function it_sums_the_order_total(array $items, int $expected): void
{
    self::assertSame($expected, (new Order($items))->total());
}
```

## BAD

```php version=8.2
// Loose comparison + non-static provider + assertTrue on a comparison
public function totals(): array { return [[[10, 5], 15]]; }

#[DataProvider('totals')]
public function testTotal($items, $expected): void
{
    $this->assertTrue((new Order($items))->total() == $expected);
}
```

## WHY

The good version uses `assertSame()` for a strict, informative check, a `static`
provider bound by attribute, and descriptive row keys. The wrong version uses a
non-static provider (deprecated), loose `==`, and `assertTrue` on a comparison, whose
failure message hides the expected and actual values. Docblock metadata still works on
8.1 but is deprecated in PHPUnit 10.
