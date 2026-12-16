---
parent-skill: routing
purpose: recipes
layer: 2
load-when: Agent follows a step-by-step procedure within the skill
---
<!-- generated: do not edit — source: knowledge/atoms/symfony/routing/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Recipes: Symfony Routing

## Recipe: Build Rest Resource

1. Annotate the controller class with `#[Route('/api/users', name: 'api_users_')]`
so every action shares the base path and name prefix.
   - Verify: `debug:router` lists every action under the `/api/users` path
2. Add an action per verb — `#[Route('', name: 'list', methods: ['GET'])]`,
`#[Route('/{id}', name: 'show', methods: ['GET'], requirements: ['id' => '\d+'])]`,
and a POST create — so each maps to a distinct method and path.
   - Verify: Each REST operation resolves to its own named route with correct methods
3. Build links to the resource with `generateUrl('api_users_show', ['id' => $id])`,
then run `bin/console debug:router` to confirm names, paths, and methods.
   - Verify: `debug:router` shows the resource routes and generated URLs resolve back to them

## Recipe: Version An Api

1. In `config/routes.yaml`, import a controllers directory under a
`prefix: /api/v1` and a `name_prefix: api_v1_` so the whole namespace is versioned
in one place.
   - Verify: `debug:router` shows every imported route under `/api/v1`
2. Add a second import with `prefix: /api/v2` pointing at the v2 controllers, leaving
the v1 import untouched so both versions coexist.
   - Verify: Requests to `/api/v1/...` and `/api/v2/...` both resolve independently
3. Reference routes by their version-prefixed name, e.g.
`generateUrl('api_v2_users_show', ['id' => $id])`, so callers target a specific
version explicitly.
   - Verify: Generated URLs carry the intended version prefix and match debug:router
