---
parent-skill: docker-php
purpose: core
layer: 2
load-when: Agent needs the mental model and key abstractions
---
<!-- generated: do not edit — source: knowledge/atoms/devops/docker-php/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Core guidance: Dockerizing PHP-FPM

## Install dependencies with production Composer flags

Run `composer install --no-dev --optimize-autoloader --no-interaction --prefer-dist`
in the build stage so dev tooling and unoptimized autoloading never ship.

**Why:** `--no-dev` drops test and analysis packages; `--optimize-autoloader` builds a
classmap that removes filesystem lookups on every autoload in production.

## Copy composer files before source to cache the dependency layer

Copy `composer.json` and `composer.lock`, run `composer install`, and only then
`COPY` the application source, so the vendored dependency layer is cached.

**Why:** Docker invalidates every layer after the first change; installing dependencies
before the frequently-changing source keeps that expensive step cached.

## Run PHP-FPM as a non-root user

Create an unprivileged user in the image and set `USER` so the FPM master and
workers do not run as root.

**Why:** A container escape from a root process inherits root on the host namespace;
dropping privileges limits the blast radius of a compromised worker.
