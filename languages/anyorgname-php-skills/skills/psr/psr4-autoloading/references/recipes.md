---
parent-skill: psr4-autoloading
purpose: recipes
layer: 2
load-when: Agent follows a step-by-step procedure within the skill
---
<!-- generated: do not edit — source: knowledge/atoms/psr/psr4-autoloading/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Recipes: PSR-4 Autoloading Standard

## Recipe: Psr4 Package Layout

1. Choose a top-level vendor namespace you control, e.g. `Acme\Blog\`, as the package's root prefix.
   - Verify: Every class in the package declares a namespace beginning with the chosen prefix
2. Register the prefix against a single base directory (for example `Acme\Blog\` ->
`src/`) and mirror sub-namespaces as subdirectories.
   - Verify: Class `Acme\Blog\Post` resolves to `src/Post.php`
3. Confirm each file and directory name matches its class and namespace segment case exactly.
   - Verify: The package autoloads on a case-sensitive filesystem with no class-not-found errors
