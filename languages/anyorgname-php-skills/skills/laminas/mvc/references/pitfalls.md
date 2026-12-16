---
parent-skill: mvc
purpose: pitfalls
layer: 2
load-when: Agent hits a subtle bug or unexpected behavior
---
<!-- generated: do not edit — source: knowledge/atoms/laminas/mvc/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Pitfalls: Laminas MVC

## Config or route changes ignored due to a stale cache

With `config_cache_enabled` on, edits to `module.config.php` are ignored until the cached config file is deleted.

**Why:** The merged-config cache is written once; in production or misconfigured dev it masks new routes and service definitions.

**Fix:** Delete `data/cache/*.php` (or disable `config_cache_enabled` in the local dev config) after changing merged config.

## Listener attached at wrong priority or never detached

An MvcEvent listener attached at the default priority can run after the response is set, or a short-circuit listener that never detaches keeps intercepting later events.

**Why:** Event priority controls ordering; a wrong priority means auth or error handling fires too late to change the outcome.

**Fix:** Set an explicit priority when attaching (higher runs first) and detach one-shot listeners after they fire, or scope them to a single event.

## New module missing from modules.config.php

A module whose name is not listed in `config/modules.config.php` is never loaded, so its routes and services silently do not exist.

**Why:** Laminas only bootstraps modules named in the modules list; a forgotten entry yields confusing 404s and missing-service errors.

**Fix:** Add the module name to `config/modules.config.php` (and clear the config cache) whenever you create a module.
