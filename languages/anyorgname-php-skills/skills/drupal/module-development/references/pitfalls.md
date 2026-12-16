---
parent-skill: module-development
purpose: pitfalls
layer: 2
load-when: Agent hits a subtle bug or unexpected behavior
---
<!-- generated: do not edit — source: knowledge/atoms/drupal/module-development/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Pitfalls: Drupal Module Development

## New services or hooks not picked up until cache rebuild

A newly added service, route, or hook appears to have no effect because Drupal caches its discovery data.

**Why:** Drupal builds a compiled container and hook registry; changes are invisible until the cache is rebuilt.

**Fix:** Run `drush cache:rebuild` (or `drush cr`) after adding or renaming services, routes, or hooks.

## Module refuses to install on unsupported core

The module is missing from the extend list or errors on install because core_version_requirement is absent or too narrow.

**Why:** Drupal 9+ requires core_version_requirement in .info.yml and will not enable a module whose constraint the running core does not satisfy.

**Fix:** Set `core_version_requirement: ^10 || ^11` (or the range you actually support) and remove the legacy `core: 8.x` key.

## Class not found due to PSR-4 namespace mismatch

A service class fails to load with a ClassNotFound error even though the file exists under `src/`.

**Why:** Drupal maps `Drupal\MACHINENAME` to the module `src/` directory; a namespace that does not match the machine name breaks autoloading.

**Fix:** Ensure the namespace is exactly `Drupal\MACHINENAME\...` and the file path under `src/` mirrors the sub-namespace.
