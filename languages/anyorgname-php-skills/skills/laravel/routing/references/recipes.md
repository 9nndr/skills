---
parent-skill: routing
purpose: recipes
layer: 2
load-when: Agent follows a step-by-step procedure within the skill
---
<!-- generated: do not edit — source: knowledge/atoms/laravel/routing/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Recipes: Laravel Routing

## Recipe: Model Binding

1. Name the route param after the model (`/posts/{post}`) and type-hint
`Post $post` in the controller action so Laravel resolves it automatically.
   - Verify: The action receives a hydrated Post and an unknown id returns 404.
2. Resolve by a public key with `{post:slug}` and, for nested resources, call
`->scopeBindings()` so the child must belong to the parent.
   - Verify: A slug URL resolves the model and a child id under the wrong parent returns 404.
3. Customize resolution with `Route::bind` or the model's `resolveRouteBinding`
to eager-load relations, then authorize the resolved model in the action.
   - Verify: The action authorizes the bound model and needed relations are loaded without an N+1.

## Recipe: Resource Routes

1. Run `php artisan make:controller PostController --api --model=Post` to scaffold
an API resource controller with the five action methods.
   - Verify: The controller has index, store, show, update, and destroy methods type-hinting the Post model.
2. In `routes/api.php` add `Route::apiResource('posts', PostController::class)`
inside the api middleware group so it serves stateless JSON.
   - Verify: `php artisan route:list` shows the five posts.* routes under the api middleware.
3. Constrain the id with `->whereNumber('post')`, then run `php artisan route:cache`
so the route table is compiled once for production.
   - Verify: A non-numeric id returns 404 and route:cache completes without a closure error.
