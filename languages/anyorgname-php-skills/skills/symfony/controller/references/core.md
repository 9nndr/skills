---
parent-skill: controller
purpose: core
layer: 2
load-when: Agent needs the mental model and key abstractions
---
<!-- generated: do not edit — source: knowledge/atoms/symfony/controller/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Core guidance: Symfony Controllers

## Use invokable controllers for single-action routes

When a controller serves exactly one route, implement `__invoke()` and put the
route attribute on the class or the method, keeping the class focused on one job.

**Why:** Single-action invokable controllers isolate one responsibility with its own
dependencies, which is easier to read and test than a grab-bag of unrelated actions.

## Use the json() helper for API responses

Return `$this->json($data, $status, $headers, $context)` from an
AbstractController for API endpoints; pass serialization groups via `$context`
rather than pre-encoding with `json_encode` and building a Response manually.

**Why:** `json()` runs data through the Serializer (respecting groups and normalizers)
and sets the content type; hand-encoding bypasses normalization and is error-prone.

## Redirect after a successful state change

After a successful write in a browser flow, return `redirectToRoute()` (302)
instead of rendering the result inline, following the Post/Redirect/Get pattern.

**Why:** Redirecting after a write prevents duplicate submissions on refresh and keeps a
clean URL for the resulting page.

## Set explicit, correct HTTP status codes

Return the right status for the outcome — 201 for creation, 204 for empty
success, 404 for missing resources (via `createNotFoundException()`), 422 for
validation failures — using `Response::HTTP_*` constants rather than magic ints.

**Why:** Correct status codes let clients and caches behave properly; a blanket 200 hides
errors and breaks REST semantics.
