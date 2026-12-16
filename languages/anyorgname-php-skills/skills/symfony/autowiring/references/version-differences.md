---
parent-skill: autowiring
purpose: version-differences
layer: 3
load-when: Agent targets a specific PHP/framework version
---
<!-- generated: do not edit — source: knowledge/atoms/symfony/autowiring/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Version Differences: Symfony Autowiring

## Notes

- **#[Autowire] parameters on Symfony 6.4 LTS** _(PHP >=8.1)_ — Symfony 6.4 (LTS) and 7.x support `#[Autowire]` with `service:`, `expression:`,
`env:`, and `param:` targets, letting you steer a single argument inline. Before
5.3, autowiring overrides had to live in services.yaml.
