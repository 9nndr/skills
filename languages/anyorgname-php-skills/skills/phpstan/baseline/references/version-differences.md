---
parent-skill: baseline
purpose: version-differences
layer: 3
load-when: Agent targets a specific PHP/framework version
---
<!-- generated: do not edit — source: knowledge/atoms/phpstan/baseline/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Version Differences: PHPStan Baseline

## Notes

- **Baseline format and PHP 7.4 through 8.4 support** _(PHP >=7.4)_ — `--generate-baseline` writes a neon file by default; PHPStan can also emit PHP or
JSON baselines via `--generate-baseline=phpstan-baseline.php`, and the feature
works identically across PHP 7.4 through 8.4.
- **reportUnmatchedIgnoredErrors defaults on in PHPStan 2.x** _(PHP >=7.4)_ — In PHPStan 2.x `reportUnmatchedIgnoredErrors` defaults to true, so baseline entries
that no longer match cause a failure until you regenerate; older versions were more
lenient about stale entries.
