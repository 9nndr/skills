---
parent-skill: performance
purpose: version-differences
layer: 3
load-when: Agent targets a specific PHP/framework version
---
<!-- generated: do not edit — source: knowledge/atoms/audit/performance/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Version Differences: Performance Audit

## Notes

- **Opcache preloading and JIT availability by version** _(PHP >=7.4)_ — Opcache preloading (`opcache.preload`) arrived in PHP 7.4 and the opcache JIT in 8.0;
an audit should check whether a 7.4+ project uses preloading and whether a CPU-bound
8.0+ workload could benefit from JIT, recording each as an opportunity finding.
