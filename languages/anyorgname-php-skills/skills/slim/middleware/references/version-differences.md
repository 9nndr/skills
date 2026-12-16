---
parent-skill: middleware
purpose: version-differences
layer: 3
load-when: Agent targets a specific PHP/framework version
---
<!-- generated: do not edit — source: knowledge/atoms/slim/middleware/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Version Differences: Slim Middleware

## Notes

- **Slim 4 standardized on PSR-15 middleware** _(PHP >=7.4)_ — Slim 4 uses the PSR-15 `MiddlewareInterface` signature; the Slim 3 double-pass `function ($req, $res, $next)` signature is no longer the primary contract.
