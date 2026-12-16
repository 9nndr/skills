---
parent-skill: routing
purpose: recipes
layer: 2
load-when: Agent follows a step-by-step procedure within the skill
---
<!-- generated: do not edit — source: knowledge/atoms/slim/routing/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Recipes: Slim Routing

## Recipe: Add Route

1. After creating the app, call `$app->addRoutingMiddleware()` and `$app->addErrorMiddleware(...)`.
   - Verify: Routes match and 404s render through the error handler.
2. Add `$app->get('/user/{id:[0-9]+}', Handler::class)->setName('user.show')` and read `$args['id']` in the handler.
   - Verify: The handler receives the id and returns a response.
3. In the handler write to `$response->getBody()`, set headers via the immutable response, and return it.
   - Verify: The endpoint returns the expected body, status, and content-type.
