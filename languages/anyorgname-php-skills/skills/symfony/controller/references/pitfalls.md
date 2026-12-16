---
parent-skill: controller
purpose: pitfalls
layer: 2
load-when: Agent hits a subtle bug or unexpected behavior
---
<!-- generated: do not edit — source: knowledge/atoms/symfony/controller/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Pitfalls: Symfony Controllers

## Returning a hand-built 404 instead of throwing

Returning `new Response('', 404)` for a missing resource skips Symfony's
exception handling, so error pages, logging, and the profiler do not fire.

**Why:** The framework wires 404 behavior to `NotFoundHttpException`; a bare Response
bypasses that pipeline and produces inconsistent error output.

**Fix:** Throw `$this->createNotFoundException('Order not found')` (or let the
`EntityValueResolver` throw it) so the kernel renders the proper error response.

## Reading unvalidated input with request get

Reading `$request->request->get('qty')` returns an untyped, unvalidated string
(or null), so downstream code silently mishandles missing or malformed input.

**Why:** `get()` performs no type coercion or validation; casting `(int)` a missing value
yields 0 and hides the error rather than rejecting the request.

**Fix:** Bind the input with `#[MapRequestPayload]`/`#[MapQueryString]` on a validated
DTO, or `#[MapQueryParameter] int $qty` for a single typed scalar.

## Returning a non-Response from an action

Returning a raw array or string from a controller action (without a listener that
converts it) throws `The controller must return a Response object` at runtime.

**Why:** The kernel expects a `Response`; a plain value is only accepted when a
view/kernel listener transforms it, which is not configured by default.

**Fix:** Wrap the value in a `Response` — use `$this->json($data)` for arrays or
`new Response($html)` — or register the appropriate view listener explicitly.
