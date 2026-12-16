---
parent-skill: middleware
purpose: pitfalls
layer: 2
load-when: Agent hits a subtle bug or unexpected behavior
---
<!-- generated: do not edit — source: knowledge/atoms/slim/middleware/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Pitfalls: Slim Middleware

## Forgetting to call $handler->handle()

Middleware that never calls `$handler->handle()` silently stops the chain, so the route handler never runs.

**Why:** The handler is only reached when each middleware delegates; a missing call looks like a blank or wrong response.

**Fix:** Call `$handler->handle($request)` and return its response unless you intend to short-circuit.

## Expecting request changes to propagate without passing them on

Attributes added with `$request->withAttribute(...)` do not reach the handler unless the new request is passed to `$handler->handle()`.

**Why:** PSR-7 requests are immutable, so with* returns a new object that must be forwarded explicitly.

**Fix:** Capture the new request and delegate with it: `$request = $request->withAttribute(...); return $handler->handle($request)`.

## Middleware runs in the opposite order expected

Middleware appears to run in reverse because Slim executes the stack LIFO.

**Why:** Developers assume first-added-runs-first, but the last added is outermost, so ordering bugs are common.

**Fix:** Add middleware in reverse of the desired run order, or reason explicitly with the onion model.
