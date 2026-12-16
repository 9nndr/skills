---
name: routing
description: >-
  Define routes in the Slim micro-framework — map methods and paths to handlers, group related
  routes, read route parameters, and work with PSR-7 request and response objects. Use when the user
  wants to define a Slim route mapping a method and path to a handler with $app->get or $app->post;
  the user needs to group related Slim routes under a shared path prefix or shared middleware; the
  user is reading Slim route placeholders such as {id} from the arguments passed to the handler.
  Keywords: slim, routing, routes, route-groups, route-params, psr7, php74.
license: MIT
metadata:
  author: php-skills/maintainers
  skillSchemaVersion: 2
  version: 1.0.0
  tier: '1'
  pack: slim
  status: stable
  maturity: stable
  trust:
    score: 1
    label: production-ready
    policy: activate-freely
  lifecycle: active
  review-by: '2027-06-01'
  php: '>=7.4'
  framework: slim
  framework-min: '4.0'
  tags:
    - slim
    - routing
    - routes
    - route-groups
    - route-params
    - psr7
    - php74
    - static
    - response
    - named-routes
    - immutability
    - middleware
  related:
    - php/typed-properties
    - slim/dependency-injection
  quality:
    score: 100
    display: 100 / 100
    computed-at: deterministic
---

<!-- generated: do not edit — source: knowledge/atoms/slim/routing/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Slim Routing

## When to use

- The user wants to define a Slim route mapping a method and path to a handler with $app->get or $app->post.
- The user needs to group related Slim routes under a shared path prefix or shared middleware.
- The user is reading Slim route placeholders such as {id} from the arguments passed to the handler.

## When NOT to use

- Do not choose Slim routing when the project needs a full-stack framework with ORM, templating, and scaffolding out of the box.
- Do not add a Slim route to serve a plain static asset the web server can return directly.

## Core guidance

- **Return the PSR-7 response from every handler** — A route handler must accept `(Request $request, Response $response, array $args)` and return a PSR-7 `ResponseInterface`, writing the body via `$response->getBody()->write(...)`.

## Quick recipe

1. After creating the app, call `$app->addRoutingMiddleware()` and `$app->addErrorMiddleware(...)`. (verify: Routes match and 404s render through the error handler.)
2. Add `$app->get('/user/{id:[0-9]+}', Handler::class)->setName('user.show')` and read `$args['id']` in the handler. (verify: The handler receives the id and returns a response.)
3. In the handler write to `$response->getBody()`, set headers via the immutable response, and return it. (verify: The endpoint returns the expected body, status, and content-type.)

## Best practices

- Wrap routes that share a prefix or middleware in `$app->group('/api', ...)` and attach the shared middleware to the group rather than repeating it on each route
- Because PSR-7 messages are immutable, capture the result of `withHeader()`/`withStatus()` (`$response = $response->withHeader(...)`) instead of calling them for their side effect
- Give routes a name with `->setName('user.show')` and generate URLs via the route parser (`urlFor`) rather than hardcoding path strings
- Constrain a placeholder with an inline regex (`/user/{id:[0-9]+}`) so non-matching paths fall through to a 404 instead of reaching the handler

## Anti-patterns

| Anti-pattern | Why it fails | Do instead |
| --- | --- | --- |
| json_encode + echo instead of the response body | Echoing bypasses the response object, so the content-type header and status are wrong or missing. | Write the JSON to the body and set the header via the immutable response, then return it. |
| Hardcoding URL paths across the app | Hardcoded paths break the moment a route changes and there is no single source of truth for URLs. | Name routes and build URLs with the route parser `urlFor()`. |
| Business logic inside the route closure | Fat closures are untestable and duplicate logic that belongs in an injectable, reusable service. | Point the route at an invokable controller class resolved from the container, keeping the closure thin. |

See [references/anti-patterns.md](references/anti-patterns.md).

## Common mistakes

1. **Discarded return value of withHeader()** — Calling `$response->withHeader(...)` without reassigning the result has no visible effect. Fix: Reassign: `$response = $response->withHeader('Content-Type', 'application/json')`.
2. **Echoing output instead of writing the response** — Using `echo` in a handler sends output outside the PSR-7 response, corrupting headers and buffering. Fix: Write to `$response->getBody()->write(...)` and return the response instead of echoing.
3. **Route arguments empty without the routing middleware** — Placeholder arguments arrive empty or a 404 fires unexpectedly when the routing middleware is not added. Fix: Add `$app->addRoutingMiddleware()` (and the error middleware) before running the app.

## Version notes

- **Slim 4 requires a chosen PSR-7 implementation** (PHP >=7.4) — Slim 4 decouples from a bundled PSR-7 library, so the app must install and select an implementation (e.g. slim/psr7 or nyholm/psr7) and use AppFactory; Slim 3 signatures differ.

## Security

- Not applicable — no I/O, auth, or untrusted input.

## Testing

- Activation and decision behavior are verified in `eval/scenarios/slim/routing.yaml`.

## Additional resources

- [references/anti-patterns.md](references/anti-patterns.md)
- [references/core.md](references/core.md)
- [references/examples.md](references/examples.md)
- [references/pitfalls.md](references/pitfalls.md)
- [references/recipes.md](references/recipes.md)
- [references/version-differences.md](references/version-differences.md)

## Knowledge graph

**Related:** [php/typed-properties](../../php/typed-properties/SKILL.md), [slim/dependency-injection](../../slim/dependency-injection/SKILL.md)  

<!-- graph-fragment: graph/fragments/slim/routing.yaml -->
