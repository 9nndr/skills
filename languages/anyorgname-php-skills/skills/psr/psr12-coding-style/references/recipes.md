---
parent-skill: psr12-coding-style
purpose: recipes
layer: 2
load-when: Agent follows a step-by-step procedure within the skill
---
<!-- generated: do not edit — source: knowledge/atoms/psr/psr12-coding-style/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Recipes: PSR-12 Coding Style

## Recipe: Adopt Psr12

1. Require PHP-CS-Fixer (or PHP_CodeSniffer) in `require-dev` and configure it to the
PSR-12 ruleset.
   - Verify: The tool reports violations when run against an intentionally misformatted file
2. Run the fixer across the whole repository and land the result as a single isolated
commit, then add its hash to `.git-blame-ignore-revs`.
   - Verify: `git blame` still attributes logic lines to their original authors via the ignore-revs file
3. Add a CI step that runs the checker in dry-run mode and fails the build on any violation.
   - Verify: A pull request that introduces a style violation fails CI before merge
