---
parent-skill: service-manager
purpose: recipes
layer: 2
load-when: Agent follows a step-by-step procedure within the skill
---
<!-- generated: do not edit — source: knowledge/atoms/laminas/service-manager/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Recipes: Laminas Service Manager

## Recipe: Register With Factory

1. Create a factory implementing `FactoryInterface::__invoke($container, $name, $options)`
that pulls each dependency from the container and returns the constructed service.
   - Verify: The factory returns an instance of the intended service class
2. In `module.config.php`, add the service under `service_manager.factories` with
the service class as the key and the factory class as the value.
   - Verify: `$container->get(MyService::class)` resolves without a not-found error
3. Leave the service shared for stateless collaborators; if it carries per-request
mutable state, add it to `service_manager.shared` with a value of false.
   - Verify: A stateful service returns distinct instances across two `get()` calls
