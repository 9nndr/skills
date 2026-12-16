---
parent-skill: error-handling
purpose: examples
layer: 2
load-when: Agent needs a concrete, contrastive code example
---
<!-- generated: do not edit — source: knowledge/atoms/php/error-handling/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Canonical Example: Wrap a low-level error and clean up in finally

_A repository catches a PDO failure, rethrows a domain exception, and always releases the connection._

## GOOD

```php version=8.2
try {
    $this->pdo->beginTransaction();
    $this->pdo->prepare($sql)->execute($params);
    $this->pdo->commit();
} catch (\PDOException $e) {
    $this->pdo->rollBack();
    throw new OrderPersistenceException('Could not save order', 0, $e);
} finally {
    $this->pdo->closeCursor();
}
```

## Edge Cases

### An always-throwing helper typed never

_When: A guard clause centralizes the throw_

```php version=8.2
function rejectInvalid(string $reason): never
{
    throw new InvalidOrderException($reason);
}
```

### PHP 7.4 without the never type

_When: Target runtime is PHP 7.4_

```php version=7.4
/** @return never */
function rejectInvalid(string $reason)
{
    throw new InvalidOrderException($reason);
}
```

## BAD

```php version=8.2
try {
    $this->pdo->prepare($sql)->execute($params);
} catch (\Exception $e) {
    // Loses the cause and swallows the failure — order silently not saved
}
```

## WHY

The good version rethrows a domain exception while passing `$e` as `$previous`, so the
root cause survives, and `finally` releases the cursor on every path. The wrong version
catches broadly, discards the cause, and continues as if the write succeeded. On PHP 7.4
the `never` type is expressed only as a docblock.
