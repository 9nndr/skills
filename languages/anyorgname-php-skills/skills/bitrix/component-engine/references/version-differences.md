---
parent-skill: component-engine
purpose: version-differences
layer: 3
load-when: Agent targets a specific PHP/framework version
---
<!-- generated: do not edit — source: knowledge/atoms/bitrix/component-engine/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Version Differences: Bitrix Component Engine

## Notes

- **Class-based components supersede procedural component.php** — On modern cores, components subclass `CBitrixComponent` with an
`executeComponent()` method; very old components used a procedural
`component.php` script with no class, which still runs for backward
compatibility.
- **PHP support tracks the Bitrix core version** — Modern Bitrix cores run components on PHP 7.4 through 8.2; the component engine
and stock components were not certified past 8.2 at the time of writing, so avoid
relying on PHP 8.3+ syntax in component and template code.
