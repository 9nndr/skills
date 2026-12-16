---
parent-skill: docker-php
purpose: recipes
layer: 2
load-when: Agent follows a step-by-step procedure within the skill
---
<!-- generated: do not edit — source: knowledge/atoms/devops/docker-php/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Recipes: Dockerizing PHP-FPM

## Recipe: Build Fpm Image

1. Start a `composer` build stage, copy `composer.json`/`composer.lock`, and run
`composer install --no-dev --optimize-autoloader` before copying source.
   - Verify: The build stage produces a populated `vendor/` directory
2. In a `php:<version>-fpm-alpine` runtime stage, install required extensions,
then `COPY --from=build` the application and `vendor/`, and set a non-root `USER`.
   - Verify: `docker run --rm img php -m` lists every extension the app needs
3. Copy a `docker-php-ext-opcache` ini enabling opcache with
`validate_timestamps=0` into `conf.d`, then verify throughput.
   - Verify: `php -i | grep opcache.enable` shows `On` and timestamps validation off
