---
parent-skill: autoload-psr4
purpose: version-differences
layer: 3
load-when: Agent targets a specific PHP/framework version
---
<!-- generated: do not edit — source: knowledge/atoms/composer/autoload-psr4/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Version Differences: Composer PSR-4 Autoloading

## Notes

- **Composer 2 changes optimized autoloader flags** _(PHP >=7.4)_ — Composer 2 splits the old `--optimize` behavior so `--classmap-authoritative`
implies optimization and skips the filesystem fallback entirely.
