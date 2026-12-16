---
parent-skill: autowiring
purpose: recipes
layer: 2
load-when: Agent follows a step-by-step procedure within the skill
---
<!-- generated: do not edit — source: knowledge/atoms/symfony/autowiring/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Recipes: Symfony Autowiring

## Recipe: Resolve Ambiguous Interface

1. Type-hint the constructor argument with the interface (e.g. `LoggerInterface`)
and keep `autowire: true` so the container attempts type resolution.
   - Verify: `debug:autowiring LoggerInterface` lists the interface as autowirable
2. If the interface has more than one implementation, alias it to the default in
services.yaml (`App\Notifier\NotifierInterface: '@App\Notifier\SmsNotifier'`).
   - Verify: Services type-hinting the interface receive the aliased implementation
3. Where a specific consumer needs a non-default implementation, annotate that one
argument with `#[Autowire(service: 'App\\Notifier\\EmailNotifier')]`.
   - Verify: That consumer gets the overridden service; others keep the aliased default
