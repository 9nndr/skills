---
parent-skill: docker-php
purpose: version-differences
layer: 3
load-when: Agent targets a specific PHP/framework version
---
<!-- generated: do not edit — source: knowledge/atoms/devops/docker-php/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Version Differences: Dockerizing PHP-FPM

## Notes

- **Opcache JIT available from PHP 8.0** _(PHP >=8.0)_ — The opcache JIT (`opcache.jit`, `opcache.jit_buffer_size`) is available from
PHP 8.0; on 7.4 images tune classic opcache only.
