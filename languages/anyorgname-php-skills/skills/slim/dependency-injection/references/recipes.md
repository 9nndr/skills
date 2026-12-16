---
parent-skill: dependency-injection
purpose: recipes
layer: 2
load-when: Agent follows a step-by-step procedure within the skill
---
<!-- generated: do not edit — source: knowledge/atoms/slim/dependency-injection/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Recipes: Slim Dependency Injection

## Recipe: Wire Container

1. Create a PSR-11 container (e.g. PHP-DI), add definitions, and call `AppFactory::setContainer($container)` before `AppFactory::create()`.
   - Verify: The app boots and resolves class-name handlers.
2. Add definitions binding interfaces to implementations and factory closures for configured services.
   - Verify: Requesting an interface from the container returns the bound implementation.
3. Register the route with `Controller::class` and declare its dependencies as constructor parameters.
   - Verify: The controller runs with its dependencies injected.
