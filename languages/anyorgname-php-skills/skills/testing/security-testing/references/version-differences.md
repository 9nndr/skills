---
parent-skill: security-testing
purpose: version-differences
layer: 3
load-when: Agent targets a specific PHP/framework version
---
<!-- generated: do not edit — source: knowledge/atoms/testing/security-testing/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Version Differences: PHP Security Testing

## Notes

- **composer audit ships with Composer 2.4+** _(PHP >=8.1)_ — `composer audit` for scanning installed packages against the advisory database is
built in from Composer 2.4; on older Composer use the `roave/security-advisories`
package or the `local-php-security-checker` binary instead.
- **Pest arch presets help enforce security invariants** _(PHP >=8.1)_ — Pest 2+ arch tests (`arch()->expect(...)`) and Pest 3's expanded presets let you
assert security invariants such as "no debug functions" or "controllers depend on a
policy", complementing per-request security tests.
