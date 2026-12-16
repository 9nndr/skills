---
parent-skill: service-layer
purpose: version-differences
layer: 3
load-when: Agent targets a specific PHP/framework version
---
<!-- generated: do not edit — source: knowledge/atoms/architecture/service-layer/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Version Differences: Service Layer (Application Services)

## Notes

- **Immutable input DTOs with PHP 8.1 readonly** _(PHP >=8.1)_ — PHP 8.1 readonly promoted properties make the service's input and result DTOs immutable in a
couple of lines, so the use case receives a fixed request.
- **Property hooks tidy result DTOs in PHP 8.4** _(PHP >=8.4)_ — From PHP 8.4, property hooks let a result DTO expose a computed field (a formatted total) without
a separate getter, keeping the service's output object small.
