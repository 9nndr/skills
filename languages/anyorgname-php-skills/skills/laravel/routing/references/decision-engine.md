---
parent-skill: routing
purpose: decision-engine
layer: 1
load-when: Agent must choose between implementation approaches
---
<!-- generated: do not edit — source: knowledge/atoms/laravel/routing/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Decision Engine: Laravel Routing

> Walk this engine before choosing an implementation path.

## Decision Tree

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

## Priority Matrix

| Rank | Option | Choose when | Avoid when |
| --- | --- | --- | --- |
| 1 | apiResource | You expose stateless JSON CRUD to SPA or mobile clients and want the standard<br>five endpoints without HTML form routes. | The endpoint needs server-rendered create and edit pages, or it is a single<br>non-CRUD action. |
| 2 | resource | You render CRUD in the browser and need the create and edit form routes in<br>addition to the standard actions. | The consumer is a JSON client that never renders create or edit forms, where the<br>extra routes are dead surface. |
| 3 | Invokable controller | The endpoint is one focused action (publish, export, webhook) that does not fit<br>the CRUD verbs but should stay cacheable and testable. | The endpoint is part of a full CRUD set — a resource or apiResource keeps those<br>routes consistent instead. |
| 4 | Closure | A throwaway prototype or a local-only debug endpoint where route caching does<br>not matter. | Any production route — closures cannot be cached and are hard to test, so use a<br>controller or Route::view instead. |

## Decision Table

| Condition | Action | Verify |
| --- | --- | --- |
| An API endpoint expects CSRF tokens or session cookies, or returns HTML redirects<br>on validation failure, because it was placed in routes/web.php. | Move the endpoint to routes/api.php (the api middleware group) so it is stateless<br>and returns JSON 422 responses instead of session redirects. | The endpoint accepts token auth, needs no CSRF token, and returns JSON errors. |
| A model-bound action 404s for valid ids because the route param name does not<br>match the type-hinted variable, or a custom binding key column is wrong. | Align the route param name with the controller variable (`{post}` and<br>`Post $post`), or set the key with `{post:slug}` or `getRouteKeyName()`. | A valid id or slug resolves the model and only truly missing keys return 404. |
| `php artisan route:cache` aborts with a serialization error because at least one<br>route still uses a closure handler. | Find the closure route in `route:list`, move it into a controller or invokable<br>action, and reference it as a class-method array, then re-run route:cache. | route:cache completes and bootstrap/cache/routes-*.php is written. |
| A nested URL like `/users/{user}/posts/{post}` returns a post that belongs to a<br>different user because the binding is not scoped to the parent. | Add `->scopeBindings()` to the route or group so the child is resolved through<br>the parent relationship, then authorize the resolved model in the action. | A child id that does not belong to the URL parent returns 404 instead of the record. |
| A route that exists in the route files returns 404, often because a stale route<br>cache is served or a wildcard route registered earlier shadows it. | Run `php artisan route:list` to confirm registration, then `route:clear` to drop<br>a stale cache and reorder specific routes before wildcards. | `route:list` shows the route and the URL resolves after clearing the cache. |
