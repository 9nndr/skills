---
parent-skill: pest-basics
purpose: version-differences
layer: 3
load-when: Agent targets a specific PHP/framework version
---
<!-- generated: do not edit — source: knowledge/atoms/testing/pest-basics/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Version Differences: Pest PHP Testing Basics

## Notes

- **Architecture tests ship with Pest 2 and later** _(PHP >=8.1)_ — The `arch()` API for architecture tests (`arch()->expect('App')->toUseStrictTypes()`)
is available from Pest 2, with more presets added in Pest 3.
- **Pest 3 requires PHP 8.1 and PHPUnit 11** _(PHP >=8.1)_ — Pest 3 targets PHP 8.1+ and runs on PHPUnit 11; on PHP 8.0 stay on the last
compatible Pest 1/2 line or use plain PHPUnit.
