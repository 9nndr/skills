---
parent-skill: connection-pooling
purpose: examples
layer: 2
load-when: Agent needs a concrete, contrastive code example
---
<!-- generated: do not edit — source: knowledge/atoms/databases/connection-pooling/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Canonical Example: Persistent PDO with reconnect-once and clean request state

_A PHP-FPM app wants to reuse database connections across requests without
leaking transaction state or dying on a stale socket._

## GOOD

```php version=8.1
function db(): PDO
{
    static $pdo = null;
    if ($pdo === null) {
        $pdo = new PDO('mysql:host=db;dbname=app', 'app_ro', $pw, [
            PDO::ATTR_PERSISTENT => true,          // reuse the socket per worker
            PDO::ATTR_ERRMODE    => PDO::ERRMODE_EXCEPTION,
            PDO::ATTR_EMULATE_PREPARES => false,
        ]);
    }
    return $pdo;
}

// reconnect once if the pooled connection went away
function query(string $sql, array $args): array
{
    try {
        $st = db()->prepare($sql);
        $st->execute($args);
        return $st->fetchAll();
    } catch (PDOException $e) {
        if (($e->errorInfo[1] ?? 0) === 2006) { // server has gone away
            $st = db()->prepare($sql);
            $st->execute($args);
            return $st->fetchAll();
        }
        throw $e;
    }
}
```

## Edge Cases

### Reset lingering transaction state at request end

_When: A request might return with an open transaction on a persistent connection_

```php version=8.1
register_shutdown_function(function () {
    if (isset($GLOBALS['pdo']) && $GLOBALS['pdo']->inTransaction()) {
        $GLOBALS['pdo']->rollBack(); // never leak an open txn to the next request
    }
});
```

### External pooler instead of per-worker persistence

_When: Many hosts must share few backend connections_

```php version=7.4
// point the DSN at ProxySQL/PgBouncer; the pooler owns backend reuse
$pdo = new PDO('mysql:host=proxysql;port=6033;dbname=app', 'app_ro', $pw);
```

## BAD

```php version=8.1
// new connection on every call, no reuse, no gone-away handling
function query(string $sql, array $args): array
{
    $pdo = new PDO('mysql:host=db;dbname=app', 'app_ro', $pw); // full handshake each call
    $st = $pdo->prepare($sql);
    $st->execute($args);
    return $st->fetchAll();
}
```

## WHY

The good version keeps one persistent connection per worker, retries once on a
gone-away error, and guarantees no open transaction leaks to the next request.
The wrong version reconnects on every query — paying the full handshake each
time and multiplying connection count — with no recovery from a dead socket.
