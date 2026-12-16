---
parent-skill: deployment-strategies
purpose: core
layer: 2
load-when: Agent needs the mental model and key abstractions
---
<!-- generated: do not edit — source: knowledge/atoms/devops/deployment-strategies/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Core guidance: PHP Deployment Strategies

## Gate the cutover on a health check

Route traffic to a new release only after a readiness/health endpoint confirms
the app booted, connected to its dependencies, and warmed critical caches.

**Why:** Cutting over blindly sends users to a process that may still be booting or
failing to reach the database, causing a visible outage.

## Retain previous releases for instant rollback

Keep the last few release directories (or image tags) so rollback is an
instant symlink flip or image redeploy, and prune older ones on a schedule.

**Why:** If the previous release is already on the host, recovery is seconds; if it must
be rebuilt, an incident stretches to minutes while users see errors.

## Reload PHP-FPM and opcache after the symlink flip

After swapping the release, gracefully reload PHP-FPM (or reset opcache) so
workers pick up the new code path instead of serving cached bytecode.

**Why:** Long-lived FPM workers and opcache (especially `validate_timestamps=0`) keep the
old code resolved until the pool reloads, so the swap alone is not enough.

## Warm opcache and app caches before cutover for steady latency

Before routing traffic, prime opcache and application caches on the new release
(a health-check request or a warmup command) so the first users do not pay the cold cost.

**Why:** A freshly reloaded release has an empty opcache and cold caches; cutting over
cold spikes latency and CPU until it warms, which a pre-cutover warmup avoids.
