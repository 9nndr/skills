---
parent-skill: controllers
purpose: version-differences
layer: 3
load-when: Agent targets a specific PHP/framework version
---
<!-- generated: do not edit — source: knowledge/atoms/cakephp/controllers/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Version Differences: CakePHP Controllers

## Notes

- **CakePHP 5 requires PHP 8.1 and typed controller signatures** — CakePHP 5 requires PHP 8.1+ and ships stricter types on the request/response objects
and component APIs, so actions and component hooks should use the typed signatures
rather than the looser CakePHP 4 forms.
