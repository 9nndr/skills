---
parent-skill: framework-structure
purpose: recipes
layer: 2
load-when: Agent follows a step-by-step procedure within the skill
---
<!-- generated: do not edit — source: knowledge/atoms/spiral/framework-structure/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Recipes: Spiral Framework Structure

## Recipe: Register Service

1. Create a bootloader extending `Spiral\Boot\Bootloader\Bootloader` under
`app/src/Application/Bootloader` with the binding you want to register.
   - Verify: The class autoloads from the conventional bootloader namespace
2. In `defineSingletons()` return `[ReportService::class => ReportService::class]`
(or a factory closure) so the container resolves one stateless instance.
   - Verify: The container resolves ReportService without manual construction
3. Add the bootloader to the Kernel's application bootloader list so it boots with the
app; declare `DEPENDENCIES` if it needs another bootloader's bindings first.
   - Verify: Resolving the service succeeds after a fresh worker start
