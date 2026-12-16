---
parent-skill: class-constants
purpose: examples
layer: 2
load-when: Agent needs a concrete, contrastive code example
---
<!-- generated: do not edit — source: knowledge/atoms/php/class-constants/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Canonical Example: Scope and resolve a class constant deliberately

_A retry limit belongs to a class hierarchy and should be private and overridable per subclass._

## GOOD

```php version=8.3
class HttpClient
{
    protected const int MAX_RETRIES = 3;

    public function retries(): int
    {
        return static::MAX_RETRIES; // late static binding — subclasses can override
    }
}

final class AggressiveClient extends HttpClient
{
    protected const int MAX_RETRIES = 10;
}
```

## Edge Cases

### Value is fixed for the whole hierarchy

_When: No subclass should change the limit_

```php version=8.1
final protected const MAX_RETRIES = 3; // cannot be redefined
// reference with self::MAX_RETRIES
```

### PHP 7.4 without typed constants

_When: Target runtime is PHP 7.4_

```php version=7.4
protected const MAX_RETRIES = 3; // no type; still private/protected-capable since 7.1
```

## BAD

```php version=8.3
class HttpClient
{
    public const MAX_RETRIES = 3; // leaks an implementation detail as public API

    public function retries(): int
    {
        return self::MAX_RETRIES; // self:: ignores subclass overrides
    }
}
```

## WHY

A `protected const` keeps the limit out of the public API, and `static::` lets a
subclass override it. Using `public const` exposes an internal detail callers can
depend on, and `self::` silently ignores the override so `AggressiveClient` still
retries three times. On PHP 7.4, drop the type but keep the visibility modifier.
