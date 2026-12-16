---
parent-skill: eloquent-relationships
purpose: recipes
layer: 2
load-when: Agent follows a step-by-step procedure within the skill
---
<!-- generated: do not edit — source: knowledge/atoms/laravel/eloquent-relationships/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Recipes: Eloquent Relationships

## Recipe: Define One To Many

1. Add the foreign key to the child table in a migration —
`$table->foreignId('user_id')->constrained()->cascadeOnDelete();`.
   - Verify: The migration runs and the `posts.user_id` column with its index exists.
2. Declare `hasMany(Post::class)` on the parent and `belongsTo(User::class)` on the
child model.
   - Verify: `$user->posts` returns a Collection and `$post->user` returns the owning User.
3. In the controller or query, eager load the relation with `User::with('posts')->get()`
wherever it is read in a loop.
   - Verify: The endpoint runs a constant number of queries regardless of user count.

## Recipe: Define Many To Many

1. Create a pivot migration named for both models in singular alphabetical order
(`role_user`) with both foreign keys and any extra pivot columns.
   - Verify: The `role_user` table exists with `role_id` and `user_id` foreign keys.
2. Declare `belongsToMany(Role::class)->withPivot('expires_at')->withTimestamps()`
on User and the mirror relation on Role.
   - Verify: `$user->roles` returns the linked roles with pivot data accessible.
3. Manage the links with `$user->roles()->sync($ids)` to replace the full set or
`attach($id, ['expires_at' => $when])` to add one with pivot data.
   - Verify: After sync, `$user->roles()->pluck('id')` matches the intended id set.
