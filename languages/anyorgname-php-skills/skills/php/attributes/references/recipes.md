---
parent-skill: attributes
purpose: recipes
layer: 2
load-when: Agent follows a step-by-step procedure within the skill
---
<!-- generated: do not edit — source: knowledge/atoms/php/attributes/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Recipes: PHP Attributes

## Recipe: Build Route Attribute

1. Create the attribute class marked `#[Attribute(Attribute::TARGET_METHOD)]` with a
promoted typed constructor holding the route `$path` and `$method`.
   - Verify: The class can be placed above a controller method without an IDE warning
2. Place `#[Route('/users/{id}', method: 'GET')]` directly above the handler method
so the route lives with the code it maps to.
   - Verify: The attribute arguments match the constructor signature exactly
3. At boot, reflect each controller, call
`$method->getAttributes(Route::class)` then `->newInstance()`, and register the
resulting routes into a cached table.
   - Verify: A request to the declared path dispatches to the annotated method
