---
parent-skill: autoload-psr4
purpose: recipes
layer: 2
load-when: Agent follows a step-by-step procedure within the skill
---
<!-- generated: do not edit — source: knowledge/atoms/composer/autoload-psr4/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Recipes: Composer PSR-4 Autoloading

## Recipe: Setup Psr4

1. Add an `autoload.psr-4` entry mapping your root namespace to its source directory,
e.g. `"App\\": "src/"`.
   - Verify: composer.json contains the `App\\` -> `src/` mapping under `autoload.psr-4`
2. Run `composer dump-autoload` so Composer regenerates the loader with the new mapping.
   - Verify: A fresh `vendor/composer/autoload_psr4.php` includes the new prefix
3. Require `vendor/autoload.php` and instantiate a mapped class to confirm resolution,
e.g. `new App\Http\Kernel()`.
   - Verify: The class instantiates without a class-not-found error
