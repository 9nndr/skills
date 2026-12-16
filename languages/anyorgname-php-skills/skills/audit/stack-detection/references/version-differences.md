---
parent-skill: stack-detection
purpose: version-differences
layer: 3
load-when: Agent targets a specific PHP/framework version
---
<!-- generated: do not edit — source: knowledge/atoms/audit/stack-detection/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Version Differences: Audit — Stack Detection

## Notes

- **composer.lock and PHP platform config** — composer.lock records `platform-overrides` and a `content-hash`; when a
`config.platform.php` override is set, resolved versions may differ from the host
PHP, so read the override before trusting the runtime for version-specific findings.
