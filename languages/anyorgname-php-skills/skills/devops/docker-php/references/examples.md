---
parent-skill: docker-php
purpose: examples
layer: 2
load-when: Agent needs a concrete, contrastive code example
---
<!-- generated: do not edit — source: knowledge/atoms/devops/docker-php/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Canonical Example: Multi-stage PHP-FPM Dockerfile for production

_Building a lean, reproducible PHP-FPM production image with cached dependencies and opcache._

## GOOD

```dockerfile version=8.3
# syntax=docker/dockerfile:1
FROM composer:2 AS build
WORKDIR /app
COPY composer.json composer.lock ./
RUN composer install --no-dev --optimize-autoloader --no-interaction --prefer-dist
COPY . .
RUN composer dump-autoload --optimize --classmap-authoritative

FROM php:8.3.14-fpm-alpine AS runtime
RUN apk add --no-cache icu-libs \
 && docker-php-ext-install pdo_mysql intl opcache
COPY docker/opcache.ini /usr/local/etc/php/conf.d/opcache.ini
WORKDIR /var/www
COPY --from=build /app /var/www
RUN addgroup -g 1000 app && adduser -D -u 1000 -G app app
USER app
```

## Edge Cases

### Production opcache ini shipped with the image

_When: You need the `validate_timestamps=0` throughput win_

```ini version=8.3
opcache.enable=1
opcache.validate_timestamps=0
opcache.memory_consumption=256
opcache.max_accelerated_files=20000
```

### PHP 7.4 runtime without JIT

_When: The target runtime is still on PHP 7.4_

```dockerfile version=7.4
FROM php:7.4.33-fpm-alpine AS runtime
RUN docker-php-ext-install pdo_mysql opcache
```

## BAD

```dockerfile version=8.3
# single stage: ships Composer + git + build headers, uses a floating tag
FROM php:latest
COPY . /var/www
RUN curl -sS https://getcomposer.org/installer | php \
 && php composer.phar install
```

## WHY

The multi-stage build discards Composer and compilers, pins the exact PHP tag for
reproducibility, caches the dependency layer, and runs as a non-root user. The wrong
version uses a floating `latest` tag and bakes build tooling into the runtime, tripling
size and attack surface. On PHP 7.4, JIT is unavailable but the same multi-stage shape holds.
