---
parent-skill: docker-php
purpose: pitfalls
layer: 2
load-when: Agent hits a subtle bug or unexpected behavior
---
<!-- generated: do not edit — source: knowledge/atoms/devops/docker-php/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Pitfalls: Dockerizing PHP-FPM

## Package manager cache bloats the image

Leaving `apt`/`apk` caches and build-only `-dev` packages in the final layer inflates the image by hundreds of MB.

**Why:** Each cached index and header library is committed into the layer and ships to every host that pulls the image.

**Fix:** Use `apk add --no-cache`, or for apt run `rm -rf /var/lib/apt/lists/*` in the
same `RUN`, and remove build-only packages after compiling extensions.

## Assuming PHP extensions ship with the base image

The official PHP images ship a minimal extension set; `pdo_mysql`, `intl`, `gd`, and `zip` are not present by default.

**Why:** Code works locally but the container fatals at runtime with "undefined function" or a missing driver.

**Fix:** Install extensions explicitly with `docker-php-ext-install` (or `pecl install`
plus `docker-php-ext-enable`) in the build stage and verify with `php -m`.

## validate_timestamps=0 serves stale code after a deploy

With `opcache.validate_timestamps=0`, editing files in a running container has no effect — PHP keeps serving the cached bytecode.

**Why:** Teams patch a live container, see no change, and lose hours; opcache only reloads on process restart or a new image.

**Fix:** Treat the image as immutable — build a new image per release and restart the
container; never hot-edit files in a `validate_timestamps=0` production container.
