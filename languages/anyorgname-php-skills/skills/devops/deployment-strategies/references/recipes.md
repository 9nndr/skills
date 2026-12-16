---
parent-skill: deployment-strategies
purpose: recipes
layer: 2
load-when: Agent follows a step-by-step procedure within the skill
---
<!-- generated: do not edit — source: knowledge/atoms/devops/deployment-strategies/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Recipes: PHP Deployment Strategies

## Recipe: Atomic Release

1. Copy or extract the immutable artifact into `releases/<timestamp>` and run the
expand-phase migrations against the shared database.
   - Verify: The new release directory exists and expand migrations applied cleanly
2. Warm the new release, hit its health endpoint, and only on success atomically
repoint the `current` symlink and reload PHP-FPM.
   - Verify: The health check passes and `current` now resolves to the new release
3. Watch error and latency signals; if healthy, prune old releases and later run
contract migrations, otherwise flip `current` back to the previous release.
   - Verify: Metrics are green and either old releases pruned or rollback completed
