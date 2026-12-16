---
parent-skill: hooks-actions
purpose: examples
layer: 2
load-when: Agent needs a concrete, contrastive code example
---
<!-- generated: do not edit — source: knowledge/atoms/wordpress/hooks-actions/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Canonical Example: Register an action callback with priority and accepted args

_Run code at a WordPress lifecycle point — hook the right action, pass the callable
(not its result), and declare priority and accepted args when needed._

## GOOD

```php version=8.1
add_action('wp_enqueue_scripts', 'acme_enqueue_assets');   // callable, no parentheses
function acme_enqueue_assets(): void {
    wp_enqueue_style('acme', plugins_url('css/app.css', __FILE__), [], '1.0.0');
}

// needs the extra $update arg → accepted_args = 2, later priority
add_action('save_post', 'acme_on_save', 20, 2);
function acme_on_save(int $postId, WP_Post $post): void {
    // side-effect only; actions ignore return values
}
```

## Edge Cases

### Detach a default callback

_When: A theme or core callback must be removed_

```php version=8.1
// must match the exact callback reference and priority it was added with
remove_action('wp_head', 'wp_generator');
```

## BAD

```php version=8.1
// calls the function now and hooks its return value → never fires on the event
add_action('init', acme_setup());

// callback wants two args but accepted_args left at default 1 → $post is null
add_action('save_post', 'acme_on_save');
```

## WHY

The good version passes callables by reference, hooks on the correct action, and
raises priority and accepted_args when the callback needs later ordering or extra
parameters. The wrong version invokes the function at registration time (so nothing
is attached) and starves the callback of arguments by leaving accepted_args at 1.
