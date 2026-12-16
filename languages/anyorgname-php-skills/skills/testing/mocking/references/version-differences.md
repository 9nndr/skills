---
parent-skill: mocking
purpose: version-differences
layer: 3
load-when: Agent targets a specific PHP/framework version
---
<!-- generated: do not edit — source: knowledge/atoms/testing/mocking/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Version Differences: PHPUnit Test Doubles and Mocking

## Notes

- **Prophecy unbundled from PHPUnit 10** _(PHP >=8.1)_ — From PHPUnit 10 (PHP 8.1+) Prophecy is no longer bundled; install
`phpspec/prophecy-phpunit` explicitly, or use the built-in mock builder or Mockery.
