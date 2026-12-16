---
parent-skill: psr7-http-messages
purpose: version-differences
layer: 3
load-when: Agent targets a specific PHP/framework version
---
<!-- generated: do not edit — source: knowledge/atoms/psr/psr7-http-messages/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Version Differences: PSR-7 HTTP Messages

## Notes

- **PSR-17 factories complement PSR-7** _(PHP >=7.4)_ — PSR-17 defines the factory interfaces for creating PSR-7 objects, and PSR-15 defines
middleware and request handlers on top of PSR-7; use them together for portable code.
