---
parent-skill: mvc
purpose: version-differences
layer: 3
load-when: Agent targets a specific PHP/framework version
---
<!-- generated: do not edit — source: knowledge/atoms/laminas/mvc/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Version Differences: Laminas MVC

## Notes

- **Laminas MVC 3 uses the component installer for module config** — From laminas-mvc 3, `laminas-component-installer` auto-registers packages into
`config/modules.config.php`, and the MVC bundle is split into focused components.
