---
parent-skill: service-container
purpose: recipes
layer: 2
load-when: Agent follows a step-by-step procedure within the skill
---
<!-- generated: do not edit — source: knowledge/atoms/symfony/service-container/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Recipes: Symfony Service Container Basics

## Recipe: Register Service

1. In `config/services.yaml`, ensure `_defaults` sets `autowire: true`,
`autoconfigure: true`, and `public: false`, and that `App\:` loads `../src/`.
   - Verify: New classes under `src/` are picked up as private, autowired services
2. Create the service class under `src/` with constructor dependencies type-hinted;
the resource glob registers it under its FQCN id with no explicit entry.
   - Verify: `debug:container App\Service\Foo` shows the service as private and autowired
3. For any scalar or ambiguous argument, add a `_defaults.bind` entry (e.g.
`$projectDir: '%kernel.project_dir%'`) or an interface alias, rather than a full
per-service definition.
   - Verify: The service constructs correctly and `debug:container` shows the bound value
