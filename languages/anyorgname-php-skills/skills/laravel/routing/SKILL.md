---
name: routing
description: >-
  Define and organize Laravel routes — closures vs controllers, the web and api middleware groups,
  route model binding, resource and API resource routes, named routes, groups and prefixes, and
  route caching for production. Use when the user is building JSON API endpoints and needs the api
  middleware group, apiResource routes, or stateless routing; the user is defining routes and needs
  to choose closures vs controllers, groups, prefixes, or named routes; the user wants route model
  binding, resource or API resource routes, or route caching for a Laravel app. Keywords: routing,
  routes, api, middleware, route-model-binding, resource-routes, named-routes, route-caching,
  controllers, http, input, validation, laravel.
license: MIT
metadata:
  author: php-skills/maintainers
  skillSchemaVersion: 2
  version: 1.0.0
  tier: '2'
  pack: laravel
  status: stable
  maturity: stable
  trust:
    score: 1
    label: production-ready
    policy: activate-freely
  lifecycle: active
  review-by: '2027-06-01'
  php: '>=8.1'
  framework: laravel
  framework-min: '10.0'
  framework-max: 12.x
  tags:
    - routing
    - routes
    - api
    - middleware
    - route-model-binding
    - resource-routes
    - named-routes
    - route-caching
    - controllers
    - http
    - input
    - validation
  requires:
    - laravel/service-container
  related:
    - api/openapi
    - security/jwt-php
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

<!-- generated: do not edit — source: knowledge/atoms/laravel/routing/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Laravel Routing

## When to use

- The user is building JSON API endpoints and needs the api middleware group, apiResource routes, or stateless routing.
- The user is defining routes and needs to choose closures vs controllers, groups, prefixes, or named routes.
- The user wants route model binding, resource or API resource routes, or route caching for a Laravel app.

## When NOT to use

- Do not define HTTP routes for CLI-only entry points; register console commands and scheduled tasks instead.
- Do not use routing guidance to design business logic, service classes, or database queries; route files should only map URLs to handlers.

## Core guidance

- **Choose apiResource for JSON, resource for HTML CRUD** — Use `Route::apiResource` for stateless JSON endpoints (no create/edit form
routes) and `Route::resource` for server-rendered CRUD that needs create and
edit views.
- **Prefer controller routes over closures for anything cacheable** — Point routes at controller actions (`[UserController::class, 'show']`) rather
than closures once the app is non-trivial, so `route:cache` works.
- **Reference routes by name, never by hardcoded URL** — Give every route a stable `->name('users.show')` and generate URLs with
`route('users.show', $user)` instead of hardcoding path strings.

## Decision Engine

> Walk this section before choosing an implementation path.

```text
What are you exposing — full CRUD for a model, a JSON API, a single action, or a
trivial static page?

├── Stateless JSON API consumed by clients: → api resource route — `Route::apiResource` inside the api middleware group
generates the five JSON routes and omits the create and edit form routes.

├── Full CRUD with server-rendered create and edit forms: → resource route — `Route::resource` generates the seven CRUD routes including
create and edit views; use it for server-rendered admin and web CRUD.

├── A single focused action, not full CRUD: → single-action route to an invokable controller — `Route::post('/publish',
PublishPost::class)`; keeps the route cacheable and the action testable.

└── A trivial static page with no logic: → view route — `Route::view('/about', 'about')` maps a URL straight to a template
with no controller, and it stays cacheable because it is not a closure.

```

**Full engine:** [references/decision-engine.md](references/decision-engine.md) — Decision Tree, Priority Matrix, Decision Table.

## Workflows

### Workflow: Model Binding

```text
Progress:
- [ ] Name the route param after the model (`/posts/{post}`) and type-hint
`Post $post` in the controller action so Laravel resolves it automatically
- [ ] Resolve by a public key with `{post:slug}` and, for nested resources, call
`->scopeBindings()` so the child must belong to the parent
- [ ] Customize resolution with `Route::bind` or the model's `resolveRouteBinding`
to eager-load relations, then authorize the resolved model in the action
```

1. Name the route param after the model (`/posts/{post}`) and type-hint
`Post $post` in the controller action so Laravel resolves it automatically.
   - Verify: The action receives a hydrated Post and an unknown id returns 404.
2. Resolve by a public key with `{post:slug}` and, for nested resources, call
`->scopeBindings()` so the child must belong to the parent.
   - Verify: A slug URL resolves the model and a child id under the wrong parent returns 404.
3. Customize resolution with `Route::bind` or the model's `resolveRouteBinding`
to eager-load relations, then authorize the resolved model in the action.
   - Verify: The action authorizes the bound model and needed relations are loaded without an N+1.

### Workflow: Resource Routes

```text
Progress:
- [ ] Run `php artisan make:controller PostController --api --model=Post` to scaffold
an API resource controller with the five action methods
- [ ] In `routes/api.php` add `Route::apiResource('posts', PostController::class)`
inside the api middleware group so it serves stateless JSON
- [ ] Constrain the id with `->whereNumber('post')`, then run `php artisan route:cache`
so the route table is compiled once for production
```

1. Run `php artisan make:controller PostController --api --model=Post` to scaffold
an API resource controller with the five action methods.
   - Verify: The controller has index, store, show, update, and destroy methods type-hinting the Post model.
2. In `routes/api.php` add `Route::apiResource('posts', PostController::class)`
inside the api middleware group so it serves stateless JSON.
   - Verify: `php artisan route:list` shows the five posts.* routes under the api middleware.
3. Constrain the id with `->whereNumber('post')`, then run `php artisan route:cache`
so the route table is compiled once for production.
   - Verify: A non-numeric id returns 404 and route:cache completes without a closure error.

## Best practices

- To resolve a model by slug or uuid, declare the key in the route param
(`{post:slug}`) or override `getRouteKeyName()` on the model
- Wrap related routes in `Route::middleware([...])->prefix('admin')->group(...)`
rather than repeating middleware and prefixes on every line
- For nested resources, use scoped bindings (`->scopeBindings()` or a scoped
route param) so the child is resolved as belonging to the parent

## Anti-patterns

| Anti-pattern | Why it fails | Do instead |
| --- | --- | --- |
| Business logic inside route closures | Fat closures block route caching, cannot be unit-tested in isolation, and turn the route file into an unreadable god-file. | Move the logic into a controller or invokable action and reference it from the route so it caches and is testable. |
| Hardcoding URL paths in views and redirects | Hardcoded paths break silently on any URL change and scatter the URL scheme across the codebase. | Name every route and build URLs with `route('users.edit', $user)` so a path change is a single edit. |
| Manually fetching models from raw route params | Manual lookups duplicate the not-found handling, skip binding-level scoping, and<br>treat the raw id as trusted input across many actions. | Type-hint the model in the action signature so binding resolves it, returns 404<br>on miss, and applies any scoped or custom-key binding rules. |

See [references/anti-patterns.md](references/anti-patterns.md).

## Debugging

1. **A single closure route breaks route:cache** — Closures cannot be serialized, so one closure disables caching for the entire route table. Fix: Move the closure into a controller action or an invokable controller and
reference it as `[Controller::class, 'method']` so the route serializes.
2. **A wildcard route shadows a static route** — Laravel matches routes in registration order, so a broad pattern registered earlier wins over a specific one. Fix: Register static and more specific routes before wildcard routes, or constrain
the wildcard with `->whereNumber('user')` so `create` cannot match it.
3. **New routes 404 because the route cache is stale** — When a route cache exists, Laravel ignores the route files and serves only the compiled cache until it is rebuilt. Fix: Run `php artisan route:clear` in development and `route:cache` on every deploy so
the compiled route table always reflects the current route files.
4. **Unscoped nested binding leaks other users' records** — Default model binding resolves each param independently, ignoring the parent relationship in the URL. Fix: Enable `->scopeBindings()` (or use a scoped param) so the child is queried
through the parent relationship, and still authorize the resolved model.

## Production checklist

- [ ] Every non-public route is inside a group with the correct auth (and authorization) middleware, verified against the route list.
- [ ] Production route files use controller actions only, so route:cache can serialize every route.
- [ ] Every route has a stable name and views and redirects use route() instead of hardcoded URLs.
- [ ] Route parameters are constrained with where() patterns or resolved via model binding, and remaining request input is validated in a form request.
- [ ] The deploy pipeline runs route:cache (and config:cache) so route resolution is not reparsed on every request.
- [ ] Nested route model bindings are scoped so a child resource cannot be resolved outside its parent.

## Version notes

- **The api routes file is opt-in from Laravel 11** — In Laravel 11 and 12 the `routes/api.php` file and the api middleware group are
installed on demand with `php artisan install:api`, whereas 10.x ships them by
default.
- **Automatic scoped bindings from Laravel 9** — From Laravel 9, nested resources declared with a scoped child param automatically
scope the binding, and `->scopeBindings()` is available on routes and groups
across the 10.x–12.x range.

## Security

- **Treat route params as untrusted and scope every binding** — Route parameters come straight from the URL, so constrain them with `where`
patterns, resolve them through scoped model binding, and authorize the resolved
model — never trust a raw id to imply ownership.

## Testing

- Activation and decision behavior are verified in `eval/scenarios/laravel/routing.yaml`.

## Additional resources

- [references/anti-patterns.md](references/anti-patterns.md)
- [references/core.md](references/core.md)
- [references/decision-engine.md](references/decision-engine.md)
- [references/examples.md](references/examples.md)
- [references/pitfalls.md](references/pitfalls.md)
- [references/recipes.md](references/recipes.md)
- [references/version-differences.md](references/version-differences.md)

## Knowledge graph

**Prerequisites:** [laravel/service-container](../../laravel/service-container/SKILL.md)  
**Related:** [api/openapi](../../api/openapi/SKILL.md), [security/jwt-php](../../security/jwt-php/SKILL.md)  

<!-- graph-fragment: graph/fragments/laravel/routing.yaml -->

## Skill contract

**Produces:** `http.api-routes-defined`  
**Risk:** low · **Confidence:** 0.9

<!-- contract-fragment: contracts/fragments/laravel/routing.yaml -->
