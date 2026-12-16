---
parent-skill: middleware
purpose: core
layer: 2
load-when: Agent needs the mental model and key abstractions
---
<!-- generated: do not edit — source: knowledge/atoms/slim/middleware/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Core guidance: Slim Middleware

## Place logic before or after handle() deliberately

Put request inspection and short-circuits before `$handler->handle()`, and response decoration (headers, timing) after it on the returned response.

**Why:** The position relative to handle() decides whether logic sees the incoming request or the outgoing response.

## Add middleware in reverse of desired execution

Remember Slim runs middleware LIFO: the last one added wraps the others, so add the outermost concern (e.g. error handling) last.

**Why:** Getting the order wrong means, for example, an auth check runs after body parsing rather than before, defeating its purpose.

## Scope middleware to app, group, or route

Attach middleware at the narrowest useful scope: `$app->add()` for global, group `->add()` for a section, and `$route->add()` for one route.

**Why:** Narrow scoping avoids running middleware on requests that do not need it, keeping the pipeline lean and predictable.

## Short-circuit by returning a response early

To reject a request (e.g. unauthorized), return a response directly from the middleware without calling `$handler->handle()`.

**Why:** Not delegating stops the chain, so downstream middleware and the handler never run for a rejected request.
