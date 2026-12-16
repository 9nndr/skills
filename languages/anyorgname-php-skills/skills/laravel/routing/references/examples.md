---
parent-skill: routing
purpose: examples
layer: 2
load-when: Agent needs a concrete, contrastive code example
---
<!-- generated: do not edit — source: knowledge/atoms/laravel/routing/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Canonical Example: A cacheable, scoped, named API resource route

_Expose posts nested under a user as a JSON API — routes must be cacheable
(controller handlers), scoped so a post belongs to its user, bound by slug, and
named for URL generation._

## GOOD

```php version=8.x
// routes/api.php
Route::middleware('auth:sanctum')
    ->prefix('users/{user}')
    ->name('users.')
    ->group(function () {
        Route::apiResource('posts', PostController::class)
            ->scopeBindings();            // post must belong to {user}
    });

// App\Http\Controllers\PostController
final class PostController extends Controller
{
    // {post:slug} binds by slug; scopeBindings ties it to $user
    public function show(User $user, Post $post): PostResource
    {
        $this->authorize('view', $post);  // still authorize the resolved model
        return new PostResource($post->load('comments'));
    }
}
```

## Edge Cases

### Bind the post by slug instead of id

_When: Public URLs should expose a slug, not a sequential numeric id_

```php version=8.x
Route::apiResource('posts', PostController::class)
    ->scopeBindings()
    ->parameters(['posts' => 'post:slug']); // /users/{user}/posts/{post:slug}
```

## BAD

```php version=8.x
// routes/api.php — closure breaks route:cache, no scoping, hardcoded lookups
Route::get('/users/{userId}/posts/{postId}', function ($userId, $postId) {
    $post = Post::find($postId);          // raw id, not scoped to the user
    return response()->json($post);       // any user's post leaks; no authorize()
});
```

## WHY

The good route uses a controller handler so `route:cache` works, groups shared
middleware and a name prefix, scopes the nested binding so a post must belong to
its user, binds by slug, and authorizes the resolved model. The wrong version is
a closure (uncacheable), looks the post up by a raw id with no parent scoping
(an IDOR that leaks other users' posts), and skips authorization.
