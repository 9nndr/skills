---
parent-skill: routing
purpose: core
layer: 2
load-when: Agent needs the mental model and key abstractions
---
<!-- generated: do not edit — source: knowledge/atoms/slim/routing/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Core guidance: Slim Routing

## Use groups for shared prefix and middleware

Wrap routes that share a prefix or middleware in `$app->group('/api', ...)` and attach the shared middleware to the group rather than repeating it on each route.

**Why:** Grouping keeps the prefix and cross-cutting middleware in one place, avoiding drift between related routes.

## Chain the immutable PSR-7 response

Because PSR-7 messages are immutable, capture the result of `withHeader()`/`withStatus()` (`$response = $response->withHeader(...)`) instead of calling them for their side effect.

**Why:** The with* methods return a new instance; discarding it silently loses the header or status change.

## Name routes and build URLs from names

Give routes a name with `->setName('user.show')` and generate URLs via the route parser (`urlFor`) rather than hardcoding path strings.

**Why:** Named routes decouple links from paths, so a path change does not require hunting down every hardcoded URL.

## Constrain placeholders with patterns

Constrain a placeholder with an inline regex (`/user/{id:[0-9]+}`) so non-matching paths fall through to a 404 instead of reaching the handler.

**Why:** A typed placeholder rejects malformed URLs at routing time, so the handler only ever sees the expected shape.
