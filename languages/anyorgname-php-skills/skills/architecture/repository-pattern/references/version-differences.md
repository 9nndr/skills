---
parent-skill: repository-pattern
purpose: version-differences
layer: 3
load-when: Agent targets a specific PHP/framework version
---
<!-- generated: do not edit — source: knowledge/atoms/architecture/repository-pattern/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Version Differences: Repository Pattern

## Notes

- **Readonly identifiers strengthen lookups in PHP 8.1** _(PHP >=8.1)_ — PHP 8.1 readonly properties let identifier value objects (a `CustomerId`) be immutable, so
repository lookup methods can take a typed id instead of a bare int or string.
- **Native lazy objects aid hydration in PHP 8.4** _(PHP >=8.4)_ — From PHP 8.4, native lazy objects let a repository return a placeholder aggregate that
hydrates on first use, deferring the database read without a hand-rolled proxy.
