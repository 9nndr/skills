---
parent-skill: ci-github-actions
purpose: recipes
layer: 2
load-when: Agent follows a step-by-step procedure within the skill
---
<!-- generated: do not edit — source: knowledge/atoms/devops/ci-github-actions/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Recipes: PHP CI with GitHub Actions

## Recipe: Php Ci Workflow

1. Create `.github/workflows/ci.yml` triggered on `push` and `pull_request`, with
a `strategy.matrix.php` listing the supported versions and `fail-fast: false`.
   - Verify: The workflow shows one job per PHP version on the next pull request
2. Add `shivammathur/setup-php` with the matrix version and required extensions,
then install dependencies with a cache keyed on the `composer.lock` hash.
   - Verify: A second run reports a cache hit and finishes install in seconds
3. Add a PHPStan step at a pinned level and a `pest` step (coverage on one cell),
neither using `continue-on-error`, so a regression blocks the merge.
   - Verify: Introducing a type error or failing test turns the required check red
