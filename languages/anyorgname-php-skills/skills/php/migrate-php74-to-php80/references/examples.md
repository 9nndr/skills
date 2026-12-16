---
parent-skill: migrate-php74-to-php80
purpose: examples
layer: 2
load-when: Agent needs a concrete, contrastive code example
---
<!-- generated: do not edit — source: knowledge/atoms/php/migrate-php74-to-php80/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Canonical Example: Migrate a 7.4 switch to a PHP 8.0 match expression

_A common mechanical migration — replace a value-returning `switch` (with its fall-through
and loose comparison pitfalls) with a strict `match` expression on PHP 8.0._

## GOOD

```php version=8.0
// PHP 8.0 — strict match, no break, exhaustive
$label = match ($status) {
    OrderStatus::Paid => 'Paid',
    OrderStatus::Shipped => 'Shipped',
    OrderStatus::Cancelled => 'Cancelled',
};
```

## Edge Cases

### Preserve a default only when a fall-through is intended

_When: The original switch had a default branch you must keep_

```php version=8.0
$label = match ($status) {
    OrderStatus::Paid => 'Paid',
    default => 'Unknown',
};
```

### Runtime still on 7.4 during the incremental phase

_When: The change must remain compatible with 7.4 until cut-over_

```php version=7.4
// Keep the switch until the 8.0 cut-over commit; match is a parse error on 7.4.
switch ($status) {
    case 'paid': $label = 'Paid'; break;
    default: $label = 'Unknown';
}
```

## BAD

```php version=7.4
// PHP 7.4 — switch uses loose == and needs break on every arm
switch ($status) {
    case 'paid': $label = 'Paid'; break;
    case 'shipped': $label = 'Shipped'; break;
    case 'cancelled': $label = 'Cancelled'; break;
}
```

## WHY

`match` uses strict `===` comparison, returns a value, needs no `break`, and throws
`UnhandledMatchError` on an unhandled case, so the migrated code fails fast instead of
silently falling through. Do the rewrite with Rector's PHP_80 set, but keep the `switch`
until the runtime cut-over because `match` does not parse on 7.4.
