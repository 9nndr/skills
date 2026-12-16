---
parent-skill: rate-limiter
purpose: examples
layer: 2
load-when: Agent needs a concrete, contrastive code example
---
<!-- generated: do not edit — source: knowledge/atoms/symfony/rate-limiter/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Canonical Example: Sliding-window limiter keyed by IP with a 429 response

_Throttle a public endpoint per client IP, backed by shared Redis, the idiomatic way._

## GOOD

```php version=8.2
final class SearchController extends AbstractController
{
    // 'searchLimiter' matches a framework.rate_limiter entry named 'search'
    public function __invoke(Request $request, RateLimiterFactory $searchLimiter): Response
    {
        $limiter = $searchLimiter->create($request->getClientIp());
        $limit = $limiter->consume(1);
        if (!$limit->isAccepted()) {
            return new Response('', 429, [
                'Retry-After' => $limit->getRetryAfter()->getTimestamp() - time(),
                'X-RateLimit-Remaining' => $limit->getRemainingTokens(),
            ]);
        }
        return $this->json(['results' => []]);
    }
}
```

## Edge Cases

### Limiter definition backed by Redis

_When: You need the counter shared across every worker_

```yaml version=6.4
framework:
    rate_limiter:
        search:
            policy: sliding_window
            limit: 10
            interval: '1 minute'
            cache_pool: cache.redis
```

### Key by authenticated user instead of IP

_When: Logged-in clients should share one budget across devices_

```php version=8.2
$limiter = $searchLimiter->create('user_' . $this->getUser()->getId());
```

## BAD

```php version=8.2
public function __invoke(Request $request, RateLimiterFactory $searchLimiter): Response
{
    // keyed by a spoofable header, and the result is ignored
    $limiter = $searchLimiter->create($request->headers->get('X-Client'));
    $limiter->consume(1); // no isAccepted() check — nothing is ever blocked
    return $this->json(['results' => []]);
}
```

## WHY

The good code keys by the client IP, consumes once, and returns 429 with Retry-After
when over budget, while a Redis-backed sliding window keeps the limit global. The
wrong code keys by a header the client controls and ignores the accept result, so the
limiter tracks usage but never actually throttles anyone.
