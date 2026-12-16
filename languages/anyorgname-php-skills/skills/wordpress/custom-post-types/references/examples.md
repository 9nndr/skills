---
parent-skill: custom-post-types
purpose: examples
layer: 2
load-when: Agent needs a concrete, contrastive code example
---
<!-- generated: do not edit — source: knowledge/atoms/wordpress/custom-post-types/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Canonical Example: Register a book post type with typed meta and an activation flush

_A plugin registers a "book" content type with a REST-exposed ISBN field and correct permalinks._

## GOOD

```php version=8.1
add_action('init', 'acme_register_book');
function acme_register_book(): void
{
    register_post_type('acme_book', [
        'labels'       => [
            'name'          => __('Books', 'acme'),
            'singular_name' => __('Book', 'acme'),
        ],
        'public'       => true,
        'has_archive'  => true,
        'show_in_rest' => true,                       // block editor + /wp/v2 route
        'rewrite'      => ['slug' => 'books'],
        'supports'     => ['title', 'editor', 'thumbnail', 'custom-fields'],
    ]);

    register_post_meta('acme_book', 'isbn', [
        'type'              => 'string',
        'single'            => true,
        'show_in_rest'      => true,
        'sanitize_callback' => 'sanitize_text_field',
        'auth_callback'     => fn() => current_user_can('edit_posts'),
    ]);
}

register_activation_hook(__FILE__, function (): void {
    acme_register_book();
    flush_rewrite_rules();                            // once, on activation only
});
```

## Edge Cases

### Private, admin-only type

_When: The content should not be public or have front-end URLs_

```php version=8.1
register_post_type('acme_note', [
    'public'       => false,
    'show_ui'      => true,     // still editable in wp-admin
    'show_in_rest' => true,     // still usable in the block editor
]);
```

## BAD

```php version=8.1
// registered at file load, not on init; flushed on every request
register_post_type('book', [                          // unprefixed, collision-prone key
    'public' => true,
    'rewrite' => ['slug' => 'books'],
]);
flush_rewrite_rules();                                // runs on every page load

add_post_meta($post_id, 'isbn', $_POST['isbn']);      // unsanitized, unregistered, not in REST
```

## WHY

The good version registers on `init`, uses a prefixed key, opts the type and the
`isbn` meta into REST with a sanitizer and auth check, and flushes rewrite rules
exactly once on activation. The wrong version registers at load time with an
unprefixed key, flushes on every request (a sitewide performance hit), and stores
raw request input as unregistered meta that never reaches REST.
