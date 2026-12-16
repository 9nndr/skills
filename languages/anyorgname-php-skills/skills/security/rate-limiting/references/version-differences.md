---
parent-skill: rate-limiting
purpose: version-differences
layer: 3
load-when: Agent targets a specific PHP/framework version
---
<!-- generated: do not edit — source: knowledge/atoms/security/rate-limiting/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Version Differences: Rate Limiting in PHP

## Notes

- **Framework limiters need PHP 8.0+** _(PHP >=7.4)_ — Symfony's RateLimiter component (with sliding-window and token-bucket policies) and
Laravel's `RateLimiter` facade both run on modern PHP; on PHP 7.4 use a maintained
library or a direct Redis implementation instead.
