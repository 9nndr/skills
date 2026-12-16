---
parent-skill: structure-basics
purpose: recipes
layer: 2
load-when: Agent follows a step-by-step procedure within the skill
---
<!-- generated: do not edit — source: knowledge/atoms/yii2/structure-basics/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Recipes: Yii2 Application Structure

## Recipe: Configure App

1. Create `config/web.php` returning an array with `id`, `basePath`, `components`, and `params`.
   - Verify: The entry script boots the app without configuration errors.
2. Add an entry under `components` with a `class` and its properties, then access it via `Yii::$app->id`.
   - Verify: `Yii::$app->id` returns the configured component instance.
3. Call `Yii::$container->set(Interface::class, Impl::class)` in the bootstrap so injected classes resolve automatically.
   - Verify: A controller type-hinting the interface receives the bound implementation.
