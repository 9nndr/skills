---
parent-skill: middleware
purpose: recipes
layer: 2
load-when: Agent follows a step-by-step procedure within the skill
---
<!-- generated: do not edit — source: knowledge/atoms/slim/middleware/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Recipes: Slim Middleware

## Recipe: Add Middleware

1. Create a class implementing `MiddlewareInterface` with a `process()` method.
   - Verify: The class satisfies the PSR-15 interface.
2. Do request work before `$handler->handle($request)`, then decorate the returned response after it before returning.
   - Verify: Both the request and response phases run as expected.
3. Add the middleware with `$app->add()`, group `->add()`, or `$route->add()`, remembering LIFO order.
   - Verify: The middleware runs at the intended position in the onion.
