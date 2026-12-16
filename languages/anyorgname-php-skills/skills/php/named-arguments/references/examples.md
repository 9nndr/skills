---
parent-skill: named-arguments
purpose: examples
layer: 2
load-when: Agent needs a concrete, contrastive code example
---
<!-- generated: do not edit — source: knowledge/atoms/php/named-arguments/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Canonical Example: Skip optionals and label flags with named arguments

_A wide call that sets only a late optional and passes boolean flags._

## GOOD

```php version=8.1
$slice = array_slice($items, offset: 2, preserve_keys: true);

$json = json_encode($payload, flags: JSON_PRETTY_PRINT | JSON_THROW_ON_ERROR);
```

## Edge Cases

### Named arguments on a value-object constructor

_When: Same-typed parameters are easy to transpose positionally_

```php version=8.1
$money = new Money(amount: 500, currency: 'USD');
```

### PHP 7.4 fallback with positional args

_When: Target runtime is PHP 7.4_

```php version=7.4
// Must pass the skipped length argument explicitly
$slice = array_slice($items, 2, null, true);
```

## BAD

```php version=8.1
// Padding with null just to reach preserve_keys, and a bare true flag
$slice = array_slice($items, 2, null, true);
$json = json_encode($payload, JSON_PRETTY_PRINT | JSON_THROW_ON_ERROR);
```

## WHY

Named arguments let the call set only `offset` and `preserve_keys`, skipping `length`,
and label the `flags` argument so intent is visible. The positional form forces a `null`
placeholder and leaves the reader guessing what the trailing `true` controls. On PHP 7.4
positional arguments are the only option.
