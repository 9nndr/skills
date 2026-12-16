---
parent-skill: deployment-strategies
purpose: pitfalls
layer: 2
load-when: Agent hits a subtle bug or unexpected behavior
---
<!-- generated: do not edit — source: knowledge/atoms/devops/deployment-strategies/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Pitfalls: PHP Deployment Strategies

## Dropping a column mid-rollout breaks old workers

Running a destructive migration (drop/rename column) during a rolling deploy breaks the old code still serving traffic.

**Why:** While the rollout is in progress, old and new code run simultaneously against the same schema.

**Fix:** Use expand-and-contract: add the new shape, deploy dual-writing code, backfill,
then drop the old column in a later release once no code references it.

## New code deployed but opcache still serves the old bytecode

After swapping the symlink, opcache with `validate_timestamps=0` keeps serving the previous release until FPM reloads.

**Why:** The deploy looks successful but users get a mix of old and new behavior, which is maddening to debug.

**Fix:** Reload PHP-FPM (`kill -USR2`) or reset opcache as the final deploy step, or roll
the container so a fresh process loads the new code.

## FPM resolves the symlink once and pins the old path

PHP-FPM and opcache can cache the resolved real path of the `current` symlink, so a swap has no effect until reload.

**Why:** Requests keep executing the previous release's absolute path even though the symlink now points elsewhere.

**Fix:** Reload FPM after every symlink swap, or reference the release directory by its
real path in the pool config and reload on deploy.
