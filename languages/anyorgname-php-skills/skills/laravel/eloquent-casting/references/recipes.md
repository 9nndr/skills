---
parent-skill: eloquent-casting
purpose: recipes
layer: 2
load-when: Agent follows a step-by-step procedure within the skill
---
<!-- generated: do not edit — source: knowledge/atoms/laravel/eloquent-casting/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Recipes: Eloquent Attribute Casting

## Recipe: Custom Cast

1. Generate a cast with `php artisan make:cast MoneyCast` and implement
`CastsAttributes` with typed `get()` and `set()` methods.
   - Verify: The class exists under app/Casts and implements CastsAttributes.
2. In `get()`, build the value object from the stored columns; in `set()`, return
an array mapping back to the storage columns.
   - Verify: Reading the attribute returns the value object; saving persists the mapped columns.
3. Register it in the model's `casts()` method or `$casts` array —
`'price' => MoneyCast::class` — then read and write the attribute as the value object.
   - Verify: `$order->price` returns the value object and saving round-trips it to storage.
