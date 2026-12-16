---
name: routing
description: >-
  Map HTTP requests to controllers with Symfony attribute routes — path parameters and requirements,
  route naming, prefixes, method restrictions, and generating URLs for a clean API surface. Use when
  the user wants to organize an API under a route prefix, name routes consistently, or generate URLs
  from route names in Symfony; the user needs to map an HTTP path and method to a Symfony controller
  action with a; the user must capture path parameters, constrain them with requirements, or
  restrict a route to specific HTTP methods in Symfony. Keywords: routing, symfony, http,
  attributes, api, controller, url-generation, input.
license: MIT
metadata:
  author: php-skills/maintainers
  skillSchemaVersion: 2
  version: 1.0.0
  tier: '2'
  pack: symfony
  status: stable
  maturity: stable
  trust:
    score: 1
    label: production-ready
    policy: activate-freely
  lifecycle: active
  review-by: '2027-06-01'
  php: '>=8.1'
  framework: symfony
  framework-min: '6.4'
  framework-max: 7.x
  tags:
    - routing
    - symfony
    - http
    - attributes
    - api
    - controller
    - url-generation
    - input
    - framework
    - static-assets
    - methods
    - checklist
  requires:
    - symfony/controller
  related:
    - api/openapi
    - symfony/controller
    - symfony/dependency-injection
    - symfony/rate-limiter
  quality:
    score: 100
    display: 100 / 100
    computed-at: deterministic
  contract:
    contractVersion: 1
    inputs: 0
    outputs: 1
    confidence: 0.9
    risk: low
    produces:
      - http.api-routes-defined
    requires: []
---

<!-- generated: do not edit — source: knowledge/atoms/symfony/routing/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Symfony Routing

## When to use

- The user wants to organize an API under a route prefix, name routes consistently, or generate URLs from route names in Symfony.
- The user needs to map an HTTP path and method to a Symfony controller action with a
- The user must capture path parameters, constrain them with requirements, or restrict a route to specific HTTP methods in Symfony.

## When NOT to use

- Do not use this skill when the project routes with Laravel, Slim, plain PHP, or a front controller whose router has different semantics.
- Do not add application routes for static files (images, CSS, JS) that the web server or a CDN serves directly.

## Core guidance

- **Prefer attribute routes over YAML or XML config** — Declare routes with `#[Route]` attributes on the controller action, keeping the
path next to the code it serves; reserve `config/routes.yaml` for imports,
third-party bundles, and global prefixes.

## Decision Engine

> Walk this section before choosing an implementation path.

```text
How should this endpoint be exposed and matched?
├── Path captures an id or slug that feeds a lookup: → parameterized route — add a placeholder plus a requirements constraint
├── Several actions share a base path or need versioning: → prefixed group — a class-level prefix or a versioned routes.yaml import
└── One fixed path, no captured segments: → attribute route — a single
```

**Full engine:** [references/decision-engine.md](references/decision-engine.md) — Decision Tree, Priority Matrix, Decision Table.

## Workflows

### Workflow: Build Rest Resource

```text
Progress:
- [ ] Annotate the controller class with `#[Route('/api/users', name: 'api_users_')]`
so every action shares the base path and name prefix
- [ ] Add an action per verb — `#[Route('', name: 'list', methods: ['GET'])]`,
`#[Route('/{id}', name: 'show', methods: ['GET'], requirements: ['id' => '\d+'])]`,
and a POST create — so each maps to a distinct method and path
- [ ] Build links to the resource with `generateUrl('api_users_show', ['id' => $id])`,
then run `bin/console debug:router` to confirm names, paths, and methods
```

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

### Workflow: Version An Api

```text
Progress:
- [ ] In `config/routes.yaml`, import a controllers directory under a
`prefix: /api/v1` and a `name_prefix: api_v1_` so the whole namespace is versioned
in one place
- [ ] Add a second import with `prefix: /api/v2` pointing at the v2 controllers, leaving
the v1 import untouched so both versions coexist
- [ ] Reference routes by their version-prefixed name, e.g
```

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

## Best practices

- Add `requirements` (e.g
- Build links with the router — `$this->generateUrl('route_name', params)` in a
controller or `path('route_name')` in Twig — instead of concatenating literal URL
strings
- Give every route an explicit `name:` and apply a class-level `#[Route('/api/...',
name: 'api_...')]` prefix so a group shares a path segment and a name prefix in
one place
- Set `methods: ['GET']` (or the exact verbs) on every route rather than leaving it
open to all methods, so the router returns 405 for unsupported verbs

## Anti-patterns

| Anti-pattern | Why it fails | Do instead |
| --- | --- | --- |
| One catch-all route dispatching by a path segment | A catch-all bypasses Symfony's matcher, so requirements, method restrictions, and<br>URL generation no longer work, and the API surface is invisible to tooling. | Declare one explicit `#[Route]` per action with its own path, methods, and name so<br>the router handles matching and generation. |
| Hardcoding URL paths in templates and redirects | A hardcoded path breaks silently the moment the route pattern changes, and there<br>is no compile-time or console check to catch the drift. | Generate URLs by route name with `generateUrl()` / the `path()` Twig helper so a<br>route change updates every link automatically. |
| Branching on HTTP method inside one open route | It hides the real API surface from `debug:router`, defeats method-based<br>content negotiation, and returns 200 instead of 405 for wrong verbs. | Split the verbs into separate routes with `methods:` each, or use one action per<br>method so the router enforces the contract. |

See [references/anti-patterns.md](references/anti-patterns.md).

## Debugging

1. **Generating a URL without a required parameter** — The URL generator needs a value for every non-optional placeholder; omitting one
cannot produce a valid path. Fix: Pass all required parameters as the second argument, e.g.
`generateUrl('user_show', ['id' => $user->getId()])`, or give the placeholder a
route default.
2. **Unconstrained parameter matches unexpected input** — Symfony placeholders default to `[^/]+`, so without a constraint the route matches
values the action was never meant to handle. Fix: Add a `requirements` regex (e.g. `['id' => '\d+']`) or a typed parameter converter
so the router rejects input that does not fit before the controller runs.
3. **A dynamic route shadows a more specific one** — The router matches the first route whose pattern fits, so a greedy placeholder
declared earlier captures paths intended for a later literal route. Fix: Order literal routes before dynamic ones, or add a `requirements` constraint such
as `['id' => '\d+']` so the placeholder cannot match the literal segment.

## Production checklist

- [ ] Run `bin/console debug:router` and `router:match <path>` to confirm each route is
registered, ordered correctly, and matches the path you expect.
- [ ] Confirm each `#[Route]` declares `methods:` so no action silently accepts verbs it
was not designed to handle.
- [ ] Check that every route has an explicit `name:` and that links are built with the
URL generator, not hardcoded path strings.
- [ ] Ensure a literal route like `/users/new` is declared before a greedy dynamic one
like `/users/{id}` so the specific path is not shadowed.
- [ ] Verify every placeholder that reaches a database lookup or file path has a
`requirements` constraint so malformed input is rejected at the router.

## Version notes

- **Attribute routing baseline on Symfony 6.4 LTS** (PHP >=8.1) — Symfony 6.4 (LTS) treats `#[Route]` attributes as the default route source, with
class-level prefixes, `requirements`, `methods`, and `name` all expressible in the
attribute — no annotations package required.
- **Route aliases and deprecation from Symfony 7.1** (PHP >=8.1) — From Symfony 7.1 you can declare an `alias` for a route and mark it deprecated, so a
renamed route keeps working under its old name while callers migrate.

## Security

- **Constrain path parameters as untrusted input** — Treat every path placeholder as untrusted input — add a `requirements` constraint
and still validate the value in the controller before it reaches a query, file
path, or redirect target.

## Testing

- Activation and decision behavior are verified in `eval/scenarios/symfony/routing.yaml`.

## Additional resources

- [references/anti-patterns.md](references/anti-patterns.md)
- [references/core.md](references/core.md)
- [references/decision-engine.md](references/decision-engine.md)
- [references/examples.md](references/examples.md)
- [references/pitfalls.md](references/pitfalls.md)
- [references/recipes.md](references/recipes.md)
- [references/version-differences.md](references/version-differences.md)

## Knowledge graph

**Prerequisites:** [symfony/controller](../../symfony/controller/SKILL.md)  
**Related:** [api/openapi](../../api/openapi/SKILL.md), [symfony/controller](../../symfony/controller/SKILL.md), [symfony/dependency-injection](../../symfony/dependency-injection/SKILL.md), [symfony/rate-limiter](../../symfony/rate-limiter/SKILL.md)  

<!-- graph-fragment: graph/fragments/symfony/routing.yaml -->

## Skill contract

**Produces:** `http.api-routes-defined`  
**Risk:** low · **Confidence:** 0.9

<!-- contract-fragment: contracts/fragments/symfony/routing.yaml -->
