---
parent-skill: jwt-php
purpose: version-differences
layer: 3
load-when: Agent targets a specific PHP/framework version
---
<!-- generated: do not edit — source: knowledge/atoms/security/jwt-php/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Version Differences: JWT in PHP

## Notes

- **firebase/php-jwt requires a Key object since v6** _(PHP >=7.4)_ — firebase/php-jwt v6+ (PHP 7.4+) requires `JWT::decode($jwt, new Key($key, 'HS256'))`
with an explicit algorithm; the older `decode($jwt, $key, ['HS256'])` array form
was removed.
- **lcobucci/jwt 4.x needs PHP 7.4, 5.x needs PHP 8.1** _(PHP >=7.4)_ — lcobucci/jwt 4.x runs on PHP 7.4+ and validates tokens through a constraint-based
`Validator`; version 5.x requires PHP 8.1+. Pick the line that matches your
runtime and always configure signature and time constraints.
