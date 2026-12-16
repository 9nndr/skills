---
parent-skill: phpunit-basics
purpose: version-differences
layer: 3
load-when: Agent targets a specific PHP/framework version
---
<!-- generated: do not edit — source: knowledge/atoms/testing/phpunit-basics/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Version Differences: PHPUnit Testing Basics

## Notes

- **PHPUnit 10 deprecates annotations for attributes** _(PHP >=8.1)_ — PHPUnit 10 (PHP 8.1+) deprecates metadata annotations in favor of attributes and
requires static data providers; PHPUnit 11 removes the non-static provider path.
