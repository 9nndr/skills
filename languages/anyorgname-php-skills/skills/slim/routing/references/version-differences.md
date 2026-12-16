---
parent-skill: routing
purpose: version-differences
layer: 3
load-when: Agent targets a specific PHP/framework version
---
<!-- generated: do not edit — source: knowledge/atoms/slim/routing/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Version Differences: Slim Routing

## Notes

- **Slim 4 requires a chosen PSR-7 implementation** _(PHP >=7.4)_ — Slim 4 decouples from a bundled PSR-7 library, so the app must install and select an implementation (e.g. slim/psr7 or nyholm/psr7) and use AppFactory; Slim 3 signatures differ.
