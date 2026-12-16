---
parent-skill: openapi
purpose: version-differences
layer: 3
load-when: Agent targets a specific PHP/framework version
---
<!-- generated: do not edit — source: knowledge/atoms/api/openapi/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Version Differences: OpenAPI 3 for PHP APIs

## Notes

- **OpenAPI 3.1 aligns with JSON Schema; swagger-php needs 8.1 for attributes** _(PHP >=8.1)_ — OpenAPI 3.1 is a full JSON Schema 2020-12 dialect (nullable via type arrays,
webhooks) while 3.0 uses its own subset; zircote/swagger-php attribute syntax
requires PHP 8.1+, with annotation (docblock) mode as the older fallback.
