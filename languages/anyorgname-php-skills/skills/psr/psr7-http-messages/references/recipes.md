---
parent-skill: psr7-http-messages
purpose: recipes
layer: 2
load-when: Agent follows a step-by-step procedure within the skill
---
<!-- generated: do not edit — source: knowledge/atoms/psr/psr7-http-messages/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Recipes: PSR-7 HTTP Messages

## Recipe: Json Response

1. Read the body via `(string) $request->getBody()`, decode it, and validate the shape
before use.
   - Verify: A malformed or missing field is rejected before any domain logic runs
2. Create a response from the PSR-17 factory, write the encoded JSON to its stream, and
set the content type with `withHeader()`, capturing each returned instance.
   - Verify: The response has a 200 status and a `Content-Type: application/json` header
3. Return the fully built `ResponseInterface` from the handler so the emitter sends headers, status, and body.
   - Verify: The client receives the JSON payload with the expected status and no duplicated headers
