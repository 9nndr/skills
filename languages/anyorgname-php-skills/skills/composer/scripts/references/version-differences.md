---
parent-skill: scripts
purpose: version-differences
layer: 3
load-when: Agent targets a specific PHP/framework version
---
<!-- generated: do not edit — source: knowledge/atoms/composer/scripts/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Version Differences: Composer Scripts

## Notes

- **Composer 2 keeps run-script and adds exec** _(PHP >=7.4)_ — Composer 2 continues to run named scripts via `composer <name>` or
`composer run-script <name>`, and adds `composer exec` to run vendor binaries without
defining a script.
