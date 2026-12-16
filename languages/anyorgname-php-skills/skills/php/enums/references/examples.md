---
parent-skill: enums
purpose: examples
layer: 2
load-when: Agent needs a concrete, contrastive code example
---
<!-- generated: do not edit — source: knowledge/atoms/php/enums/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Canonical Example: Validate untrusted input with a backed enum

_HTTP/API input maps to a fixed enum set (order status, role)._

## GOOD

```php version=8.2
$status = OrderStatus::tryFrom($request->input('status'));
if ($status === null) {
    throw new InvalidArgumentException('Invalid status');
}
// $status is now a type-safe OrderStatus
```

## Edge Cases

### Internal enum where an invalid value is a programmer error

_When: The value comes from a trusted code path, not user input_

```php version=8.2
$status = OrderStatus::from($dto->status); // throws ValueError if invalid
```

### PHP 7.4 fallback without enums

_When: Target runtime is PHP 7.4_

```php version=7.4
$allowed = ['pending', 'paid', 'shipped'];
if (!in_array($input, $allowed, true)) {
    throw new InvalidArgumentException('Invalid status');
}
```

## BAD

```php version=8.2
// from() on user input — throws an uncaught ValueError (HTTP 500)
$status = OrderStatus::from($request->input('status'));
```

## WHY

from() throws ValueError on invalid input; uncaught, it becomes a 500 and leaks a
trace. tryFrom() returns null so the agent can validate and return 422. On PHP 7.4,
an explicit allow-list is the equivalent safe pattern.
