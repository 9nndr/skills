---
parent-skill: migrate-php74-to-php80
purpose: core
layer: 2
load-when: Agent needs the mental model and key abstractions
---
<!-- generated: do not edit — source: knowledge/atoms/php/migrate-php74-to-php80/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Core guidance: Migrate PHP 7.4 to PHP 8.0

## Resolve dependency compatibility before the runtime bump

Run `composer why-not php 8.0` and upgrade or replace every package that caps
`php` below 8.0 before raising the `platform` requirement in `composer.json`.

**Why:** A single dependency that forbids PHP 8.0 blocks `composer install` on the new
runtime, so dependency compatibility must be cleared first.

## Gate the migration with a dual-runtime CI matrix

Add PHP 8.0 to the CI matrix alongside 7.4 and keep both green until cut-over, so
the suite proves the code runs on the old and new runtime at every commit.

**Why:** Running both versions in CI catches an 8.0 break the moment it lands instead of
after a big-bang switch, keeping the branch shippable throughout the migration.

## Migrate incrementally on a long-lived branch, not big-bang

Land the migration as many small merges to the main line rather than one giant
branch: fix breaks that are already 7.4-and-8.0 compatible first, then flip the
runtime as the last, smallest change.

**Why:** Forward-compatible fixes can ship on 7.4 immediately, shrinking the risky
cut-over commit and avoiding a months-long divergent branch.
