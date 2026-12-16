---
parent-skill: validation
purpose: version-differences
layer: 3
load-when: Agent targets a specific PHP/framework version
---
<!-- generated: do not edit — source: knowledge/atoms/cakephp/validation/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Version Differences: CakePHP Validation

## Notes

- **CakePHP 5 tightens Validator and rule signatures** — CakePHP 5 (PHP 8.1+) uses stricter parameter and return types on the Validator and
RulesChecker methods, so custom rules and `validationDefault()` overrides should adopt
the typed signatures used in the 5.x API.
