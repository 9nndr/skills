---
parent-skill: rate-limiting
purpose: examples
layer: 2
load-when: Agent needs a concrete, contrastive code example
---
<!-- generated: do not edit — source: knowledge/atoms/security/rate-limiting/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Canonical Example: Atomic Redis fixed window versus a racy get-then-set

_An API caps each client to 60 requests per minute using Redis, returning 429 with
Retry-After when the limit is hit._

## GOOD

```php version=8.2
// Atomic: one INCR, EXPIRE only on first hit; correct under concurrency.
$key = "rl:{$route}:{$clientId}";
$count = $redis->incr($key);
if ($count === 1) {
    $redis->expire($key, 60);           // window TTL set once
}
if ($count > 60) {
    $ttl = $redis->ttl($key);
    http_response_code(429);
    header('Retry-After: ' . max(1, $ttl));
    exit;
}
// ... handle the request ...
```

## Edge Cases

### One-round-trip atomic limiter with a Lua script

_When: You want the increment, TTL, and limit check to be a single atomic call_

```php version=8.2
$lua = <<<'LUA'
local c = redis.call('INCR', KEYS[1])
if c == 1 then redis.call('EXPIRE', KEYS[1], ARGV[2]) end
if c > tonumber(ARGV[1]) then return -1 end
return c
LUA;
$result = $redis->eval($lua, ["rl:$route:$clientId"], [60, 60], 1);
if ($result === -1) { http_response_code(429); exit; }
```

### Resolve the real client IP behind a trusted proxy

_When: The app sits behind a load balancer that sets X-Forwarded-For_

```php version=8.2
// Only trust the hop your proxy sets; never the raw client header blindly.
$ip = trustedClientIp($request); // strips untrusted XFF entries
$key = "rl:login:{$ip}:{$username}";
```

## BAD

```php version=8.2
// Race: read, decide in PHP, then write — two concurrent requests both pass.
$key = "rl:{$route}:{$clientId}";
$count = (int) $redis->get($key);
if ($count >= 60) {
    http_response_code(500);            // wrong status, no Retry-After
    exit;
}
$redis->set($key, $count + 1);          // no TTL: window never resets
```

## WHY

The good version increments atomically, so concurrent requests get distinct counts
and the limit holds under load; it sets the TTL exactly once so the window rolls
over, and it returns 429 with Retry-After so clients back off. The wrong version
reads then writes non-atomically — two requests both read 59 and both pass, blowing
the limit — never sets a TTL so the counter never resets, and returns a 500 with no
Retry-After, hiding the throttle as an error.
