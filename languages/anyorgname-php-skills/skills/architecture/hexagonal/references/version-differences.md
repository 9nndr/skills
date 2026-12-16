---
parent-skill: hexagonal
purpose: version-differences
layer: 3
load-when: Agent targets a specific PHP/framework version
---
<!-- generated: do not edit — source: knowledge/atoms/architecture/hexagonal/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Version Differences: Hexagonal Architecture (Ports & Adapters)

## Notes

- **Pure domain modeling with PHP 8.1 features** _(PHP >=8.1)_ — PHP 8.1 enums, readonly properties, and first-class enum interfaces let the domain core
express value objects and state without any framework dependency.
- **Property hooks refine adapter mapping in PHP 8.4** _(PHP >=8.4)_ — From PHP 8.4, property hooks let an adapter expose a domain-shaped view over stored data
without a hand-written getter, keeping the mapping code in the adapter thin.
