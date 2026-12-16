---
parent-skill: migrate-php74-to-php80
purpose: recipes
layer: 2
load-when: Agent follows a step-by-step procedure within the skill
---
<!-- generated: do not edit — source: knowledge/atoms/php/migrate-php74-to-php80/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Recipes: Migrate PHP 7.4 to PHP 8.0

## Recipe: Incremental Cutover

1. Extend the CI matrix to run the suite on PHP 8.0 alongside 7.4, allowing the 8.0 job to
fail at first so the remaining breaks become visible.
   - Verify: CI shows a PHP 8.0 job whose failures list the outstanding breaking changes
2. Fix breaks one at a time — forward-compatible changes that pass on both runtimes — until
the PHP 8.0 CI job is green while 7.4 stays green.
   - Verify: Both the PHP 7.4 and PHP 8.0 CI jobs are green on the same commit
3. Raise `require.php` and `config.platform.php` to `^8.0`, drop 7.4 from the matrix, and
deploy — the cut-over is now a tiny, low-risk change.
   - Verify: Only PHP 8.0 remains in CI, it is green, and the deployed app runs on 8.0

## Recipe: Rector Automated Migration

1. Add `rector/rector` as a dev dependency and create `rector.php` enabling the `PHP_80`
set list scoped to your source paths.
   - Verify: `vendor/bin/rector --version` runs and `rector.php` lists the PHP_80 set
2. Run `vendor/bin/rector process --dry-run` and read the diff to separate safe mechanical
rewrites from any behavior-sensitive changes you will handle by hand.
   - Verify: The dry-run output is reviewed and behavior-sensitive hunks are noted for manual work
3. Run `vendor/bin/rector process`, run the test suite, and commit the rewrite as its own
change so it can be reviewed and reverted independently.
   - Verify: The suite passes after the rewrite and the commit touches only the rewritten set
