---
parent-skill: rate-limiting
purpose: examples
layer: 2
load-when: Agent needs a concrete, contrastive code example
---
<!-- generated: do not edit — source: knowledge/atoms/laravel/rate-limiting/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Canonical Example: A Redis-backed named limiter keyed by user with a JSON 429

_Throttle a multi-server JSON API — the limit must be shared across servers via
Redis, keyed by user with an IP fallback, vary by plan, and return a JSON 429
with Retry-After._

## GOOD

```php version=8.x
// AppServiceProvider::boot() — one named, dynamic, user-keyed limiter
RateLimiter::for('api', function (Request $request) {
    $perMinute = $request->user()?->isPremium() ? 240 : 60; // dynamic per plan
    return Limit::perMinute($perMinute)
        ->by($request->user()?->id ?: $request->ip())        // user, fallback IP
        ->response(fn () => response()->json(
            ['message' => 'Too many requests'], 429           // JSON 429 + Retry-After
        ));
});

// routes/api.php
Route::middleware('throttle:api')->group(function () {
    Route::apiResource('reports', ReportController::class);
});

// CACHE_STORE=redis so all servers increment one shared counter
```

## Edge Cases

### Rate-limit a non-route action such as login attempts

_When: The thing to limit is a method or command, where the throttle middleware never runs_

```php version=8.x
$key = 'login:' . $request->ip();
if (RateLimiter::tooManyAttempts($key, maxAttempts: 5)) {
    abort(429, 'Too many attempts, retry in ' . RateLimiter::availableIn($key) . 's');
}
RateLimiter::hit($key, decaySeconds: 60);
```

## BAD

```php version=8.x
// Inline literal, keyed only by IP, crashes for guests, per-node cache
Route::middleware('throttle:60,1')->group(function () { // scattered magic numbers
    Route::apiResource('reports', ReportController::class);
});

RateLimiter::for('api', fn (Request $r) =>
    Limit::perMinute(60)->by($r->user()->id) // null error for guests
);                                           // file cache: 60/min per server
```

## WHY

The good limiter is named (one policy), keyed by user with a null-safe IP
fallback, varies by plan, returns a JSON 429 with Retry-After, and is backed by
Redis so the count is shared and accurate across servers. The wrong version
scatters inline literals, throws for guests by dereferencing a null user, and on
a per-node cache lets the effective limit scale with the server count.
