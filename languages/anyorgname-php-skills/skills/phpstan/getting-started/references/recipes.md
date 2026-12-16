---
parent-skill: getting-started
purpose: recipes
layer: 2
load-when: Agent follows a step-by-step procedure within the skill
---
<!-- generated: do not edit — source: knowledge/atoms/phpstan/getting-started/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Recipes: PHPStan Getting Started

## Recipe: First Analysis

1. Install the analyser with `composer require --dev phpstan/phpstan`.
   - Verify: `vendor/bin/phpstan --version` prints a version number.
2. Create `phpstan.neon` at the project root with `parameters.level: 0` and
`parameters.paths: [src]` (add `tests` if you analyse them).
   - Verify: The file parses and lists your own source directories under paths.
3. Run `vendor/bin/phpstan analyse`; once it is green, bump `level` by one, fix the
new errors, and repeat until you reach your target level.
   - Verify: The analyser exits 0 at the current level before you raise it.
