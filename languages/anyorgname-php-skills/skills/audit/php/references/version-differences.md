---
parent-skill: php
purpose: version-differences
layer: 3
load-when: Agent targets a specific PHP/framework version
---
<!-- generated: do not edit — source: knowledge/atoms/audit/php/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Version Differences: PHP Codebase Audit

## Notes

- **Deprecations accumulating across PHP 8.1 to 8.4** _(PHP >=8.1)_ — PHP 8.1-8.4 add deprecations such as implicitly-nullable parameters, dynamic
properties, and `utf8_encode`/`utf8_decode`; an audit targeting 8.2+ should flag
these as deprecation-warning findings ranked below outright removals.
- **Symbols removed between PHP 7.4 and 8.0** _(PHP >=7.4)_ — `each()`, `create_function()`, curly-brace string/array offsets, and the real-type
`(unset)` cast were removed in PHP 8.0; auditing a 7.4 codebase targeting 8.0 must
flag every call site of these as upgrade blockers.
