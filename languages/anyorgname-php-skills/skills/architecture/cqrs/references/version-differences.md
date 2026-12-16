---
parent-skill: cqrs
purpose: version-differences
layer: 3
load-when: Agent targets a specific PHP/framework version
---
<!-- generated: do not edit — source: knowledge/atoms/architecture/cqrs/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Version Differences: CQRS (Command Query Responsibility Segregation)

## Notes

- **Immutable messages with PHP 8.1 readonly** _(PHP >=8.1)_ — PHP 8.1 readonly promoted properties let commands and queries be defined as immutable data
carriers in a couple of lines, reinforcing that a message is a fixed request.
- **Typed class constants aid message metadata in PHP 8.3** _(PHP >=8.3)_ — From PHP 8.3, typed class constants let a command or read model declare stable metadata (a
message name or version) with an enforced type on the message class.
