---
parent-skill: match-expression
purpose: examples
layer: 2
load-when: Agent needs a concrete, contrastive code example
---
<!-- generated: do not edit — source: knowledge/atoms/php/match-expression/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Canonical Example: Replace a value-returning switch with match

_Mapping an order status to a display label, migrating a loose switch to strict match._

## GOOD

```php version=8.2
$label = match ($status) {
    OrderStatus::Pending, OrderStatus::Paid => 'In progress',
    OrderStatus::Shipped                    => 'On its way',
    OrderStatus::Cancelled                  => 'Cancelled',
};
```

## Edge Cases

### Range branching with match(true)

_When: Arms test predicates rather than one equality subject_

```php version=8.2
$grade = match (true) {
    $score >= 90 => 'A',
    $score >= 80 => 'B',
    default      => 'F',
};
```

### PHP 7.4 fallback without match

_When: Target runtime is PHP 7.4_

```php version=7.4
$map = ['pending' => 'In progress', 'shipped' => 'On its way'];
$label = $map[$status] ?? 'Unknown';
```

## BAD

```php version=8.2
// Loose switch: manual breaks, == comparison, repeated assignment, silent default
switch ($status) {
    case OrderStatus::Pending:
    case OrderStatus::Paid:
        $label = 'In progress';
        break;
    default:
        $label = 'Unknown'; // hides a newly added status
}
```

## WHY

The match version compares with `===`, groups shared cases with a comma, needs no
`break`, and is assigned in one expression. Omitting `default` over the enum makes a
new case fail fast instead of silently becoming 'Unknown'. On PHP 7.4 a lookup array
is the closest safe equivalent.
