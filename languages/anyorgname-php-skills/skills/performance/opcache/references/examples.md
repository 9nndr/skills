---
parent-skill: opcache
purpose: examples
layer: 2
load-when: Agent needs a concrete, contrastive code example
---
<!-- generated: do not edit — source: knowledge/atoms/performance/opcache/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Canonical Example: A production OPcache config with atomic-deploy reset

_Configure OPcache for a production PHP-FPM app so compilation happens once, and
make deploys pick up new code without stale bytecode._

## GOOD

```ini version=8.1
; php.ini — production
opcache.enable=1
opcache.memory_consumption=256
opcache.interned_strings_buffer=24
opcache.max_accelerated_files=20011      ; prime, above the real file count
opcache.validate_timestamps=0            ; no per-request stat()
opcache.preload=/app/current/preload.php
opcache.preload_user=www-data
```
Deploy swaps the `current` symlink to the new release, then reloads FPM
(`systemctl reload php8.1-fpm`) so new code and preload take effect.

## Edge Cases

### Development override where edits must show immediately

_When: The same app runs locally and you edit files constantly_

```ini version=8.1
opcache.validate_timestamps=1
opcache.revalidate_freq=0   ; re-check files each request in dev
```

### Reset from a deploy hook instead of an FPM reload

_When: You cannot reload the service but can run a CLI hook after deploy_

```php version=8.1
// run once, post-deploy, from trusted tooling only
opcache_reset(); // note: does NOT reload opcache.preload
```

## BAD

```ini version=8.1
; validate_timestamps off, but deploy overwrites files in place and never resets
opcache.validate_timestamps=0
; result: OPcache keeps serving the OLD bytecode until FPM restarts
```

## WHY

The good config compiles once (timestamps off), sizes memory and files above the
codebase, preloads hot classes, and resets via an atomic symlink swap plus FPM
reload so new code is served immediately. The wrong config turns off timestamp
validation but overwrites files in place with no reset, so users keep getting the
previous release's code indefinitely.
