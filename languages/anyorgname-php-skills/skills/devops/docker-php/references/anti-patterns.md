---
parent-skill: docker-php
purpose: anti-patterns
layer: 1
load-when: Agent needs to avoid known bad patterns
---
<!-- generated: do not edit — source: knowledge/atoms/devops/docker-php/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Anti-patterns: Dockerizing PHP-FPM

| Anti-pattern | Why it fails | Do instead |
| --- | --- | --- |
| Baking .env and secrets into the image | Anyone who pulls the image (or reads a layer) can extract the secrets; image layers are not encrypted. | Inject configuration at runtime via environment variables or a secrets manager, and add `.env` to `.dockerignore`. |
| Single-stage image carrying Composer and compilers | Build tooling doubles or triples image size and adds a large exploitable surface in production. | Move all build tooling into a discarded build stage and copy only vendor plus source into a slim runtime stage. |
| Building FROM php:latest | The resolved PHP version drifts between builds, so a rebuild can silently jump versions and break the app. | Pin the full patch version and variant, e.g. `FROM php:8.3.14-fpm-alpine`, and bump it deliberately. |
