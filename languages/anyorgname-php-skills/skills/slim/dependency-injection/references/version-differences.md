---
parent-skill: dependency-injection
purpose: version-differences
layer: 3
load-when: Agent targets a specific PHP/framework version
---
<!-- generated: do not edit — source: knowledge/atoms/slim/dependency-injection/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Version Differences: Slim Dependency Injection

## Notes

- **Slim 4 requires an external PSR-11 container** _(PHP >=7.4)_ — Slim 4 ships without a built-in container and expects any PSR-11 container (PHP-DI, League Container) via AppFactory::setContainer; Slim 3 bundled Pimple with a different API.
