---
parent-skill: routing
purpose: pitfalls
layer: 2
load-when: Agent hits a subtle bug or unexpected behavior
---
<!-- generated: do not edit — source: knowledge/atoms/slim/routing/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Pitfalls: Slim Routing

## Discarded return value of withHeader()

Calling `$response->withHeader(...)` without reassigning the result has no visible effect.

**Why:** PSR-7 messages are immutable, so with* returns a new object and the original is unchanged.

**Fix:** Reassign: `$response = $response->withHeader('Content-Type', 'application/json')`.

## Echoing output instead of writing the response

Using `echo` in a handler sends output outside the PSR-7 response, corrupting headers and buffering.

**Why:** Slim manages output through the response body; echoed content bypasses that and can emit before headers are sent.

**Fix:** Write to `$response->getBody()->write(...)` and return the response instead of echoing.

## Route arguments empty without the routing middleware

Placeholder arguments arrive empty or a 404 fires unexpectedly when the routing middleware is not added.

**Why:** In Slim 4 the RoutingMiddleware must be registered for routes to be matched and arguments populated.

**Fix:** Add `$app->addRoutingMiddleware()` (and the error middleware) before running the app.
