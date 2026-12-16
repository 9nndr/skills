---
parent-skill: opcache
purpose: version-differences
layer: 3
load-when: Agent targets a specific PHP/framework version
---
<!-- generated: do not edit — source: knowledge/atoms/performance/opcache/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Version Differences: PHP OPcache

## Notes

- **Preloading arrived in 7.4, JIT in 8.0** _(PHP >=7.4)_ — `opcache.preload` is available from PHP 7.4; the OPcache JIT (`opcache.jit`,
`opcache.jit_buffer_size`) is new in PHP 8.0. Enabling JIT on 7.4 is ignored,
and preload config is silently unused before 7.4.
