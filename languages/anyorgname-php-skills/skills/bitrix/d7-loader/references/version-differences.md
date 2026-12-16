---
parent-skill: d7-loader
purpose: version-differences
layer: 3
load-when: Agent targets a specific PHP/framework version
---
<!-- generated: do not edit — source: knowledge/atoms/bitrix/d7-loader/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Version Differences: Bitrix D7 Loader

## Notes

- **The D7 Loader supersedes CModule::IncludeModule** — `\Bitrix\Main\Loader::includeModule()` is the current D7 way to include a module;
the legacy `CModule::IncludeModule()` remains available as a thin compatibility
wrapper over the same mechanism for older code.
