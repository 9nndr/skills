---
parent-skill: rest-design
purpose: recipes
layer: 2
load-when: Agent follows a step-by-step procedure within the skill
---
<!-- generated: do not edit — source: knowledge/atoms/api/rest-design/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Recipes: REST API Design

## Recipe: Design Resource

1. Name the resource as a plural noun and define its two base paths — the collection
(`/orders`) and the item (`/orders/{id}`).
   - Verify: The paths contain only nouns and identifiers, no verbs.
2. Assign GET (list/read), POST (create → 201 + Location), PUT/PATCH (update),
and DELETE (→ 204) to the paths, each returning the status code that matches
its outcome.
   - Verify: Each operation returns a code from the correct class for success and error.
3. Validate the request body at the boundary, return 422 with a consistent
problem-details error on failure, and serialize the resource through a response
DTO so no internal fields leak.
   - Verify: Invalid input yields a structured 422, and the success payload exposes only public fields.
