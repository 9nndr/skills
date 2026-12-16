---
parent-skill: dependency-management
purpose: recipes
layer: 2
load-when: Agent follows a step-by-step procedure within the skill
---
<!-- generated: do not edit — source: knowledge/atoms/composer/dependency-management/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Recipes: Composer Dependency Management

## Recipe: Add Dependency

1. Run `composer require vendor/package:^2.3` to add the package and record a caret
constraint in composer.json.
   - Verify: `composer.json` lists `vendor/package` under `require` with a caret constraint
2. Commit both composer.json and the regenerated composer.lock so the exact resolved
versions are shared with the team.
   - Verify: `git status` shows both composer.json and composer.lock staged together
3. In CI and on deploy, run `composer install --no-dev` so the exact locked versions
are restored without dev tooling.
   - Verify: The CI install resolves the same versions as the committed lock and exits 0
