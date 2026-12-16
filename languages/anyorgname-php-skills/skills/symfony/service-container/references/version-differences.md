---
parent-skill: service-container
purpose: version-differences
layer: 3
load-when: Agent targets a specific PHP/framework version
---
<!-- generated: do not edit — source: knowledge/atoms/symfony/service-container/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Version Differences: Symfony Service Container Basics

## Notes

- **Symfony 6.4 LTS container defaults** _(PHP >=8.1)_ — On Symfony 6.4 (LTS) and 7.x, the standard `services.yaml` ships `_defaults`
with `autowire: true` and `autoconfigure: true`, and services are private by
default; the `App\:` resource glob registers `src/` automatically.
