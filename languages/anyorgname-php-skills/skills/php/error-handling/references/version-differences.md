---
parent-skill: error-handling
purpose: version-differences
layer: 3
load-when: Agent targets a specific PHP/framework version
---
<!-- generated: do not edit — source: knowledge/atoms/php/error-handling/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Version Differences: PHP Error Handling

## Notes

- **never return type added in PHP 8.1** _(PHP >=8.1)_ — The `never` return type, for functions that always throw or exit, is available from
PHP 8.1; on 8.0 and earlier express the intent only with a `@return never` docblock.
