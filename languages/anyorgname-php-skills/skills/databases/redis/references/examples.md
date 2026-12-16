---
parent-skill: redis
purpose: examples
layer: 2
load-when: Agent needs a concrete, contrastive code example
---
<!-- generated: do not edit — source: knowledge/atoms/databases/redis/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Canonical Example: A safe cache-aside read with TTL and stampede protection

_Read a user profile through Redis as a cache in front of the database, expiring
entries and preventing a stampede when a hot key expires under load._

## GOOD

```php version=8.1
function getProfile(Redis $r, int $id): array
{
    $key = "user:v1:{$id}:profile";
    if (($hit = $r->get($key)) !== false) {
        return json_decode($hit, true);       // cache hit, no DB
    }

    // one worker recomputes; others fall through to a short retry/stale read
    $lock = "lock:{$key}";
    if ($r->set($lock, '1', ['nx', 'ex' => 10])) {
        $data = loadProfileFromDb($id);        // durable source of truth
        $ttl  = 3600 + random_int(0, 300);     // jitter avoids synchronized expiry
        $r->set($key, json_encode($data), ['ex' => $ttl]);
        $r->del($lock);
        return $data;
    }

    usleep(50_000);
    $hit = $r->get($key);
    return $hit !== false ? json_decode($hit, true) : loadProfileFromDb($id);
}
```

## Edge Cases

### Atomic rate-limit counter instead of read-modify-write

_When: You need a per-user request counter that must not race under concurrency_

```php version=8.1
$count = $r->incr("rate:{$id}:{$window}");
if ($count === 1) {
    $r->expire("rate:{$id}:{$window}", 60); // window TTL on first hit
}
$allowed = $count <= 100;
```

### predis fallback on a host without the phpredis extension

_When: The managed host cannot install C extensions, so use the pure-PHP client_

```php version=7.4
$client = new Predis\Client(['host' => '127.0.0.1', 'persistent' => true]);
$client->setex("user:v1:{$id}:profile", 3600, json_encode($data));
```

## BAD

```php version=8.1
function getProfile(Redis $r, int $id): array
{
    $key = "user:{$id}";
    $hit = $r->get($key);
    if ($hit !== false) {
        return json_decode($hit, true);
    }
    $data = loadProfileFromDb($id);
    $r->set($key, json_encode($data));   // no TTL: leaks memory forever
    return $data;                         // no lock: every concurrent miss hits the DB
}
```

## WHY

The good version namespaces and versions the key, guards recompute with a
`SET NX EX` lock, and stores with a jittered TTL so a hot key's expiry cannot
stampede the database or leak memory. The wrong version writes with no TTL (the
keyspace grows without bound) and no lock (every concurrent miss recomputes),
turning one expiry into a database overload.
