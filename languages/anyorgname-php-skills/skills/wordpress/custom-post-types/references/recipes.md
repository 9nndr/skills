---
parent-skill: custom-post-types
purpose: recipes
layer: 2
load-when: Agent follows a step-by-step procedure within the skill
---
<!-- generated: do not edit — source: knowledge/atoms/wordpress/custom-post-types/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Recipes: WordPress Custom Post Types

## Recipe: Register Meta

1. Call `register_post_meta('acme_book', 'isbn', [...])` with `'type' => 'string'`,
`'single' => true`, a `sanitize_callback`, and an `auth_callback`.
   - Verify: Saving a book stores a sanitized `isbn` value in wp_postmeta.
2. Add `'show_in_rest' => true` (or a schema array with type and format) to the
meta registration so the key round-trips through `/wp/v2/acme_book`.
   - Verify: The REST response for a book includes the `isbn` key under `meta`.

## Recipe: Register Cpt

1. Add `add_action('init', 'acme_register_book_cpt')` and define the callback in
the plugin so registration runs at the right time.
   - Verify: The callback is invoked on init and `post_type_exists('acme_book')` returns true.
2. Call `register_post_type('acme_book', $args)` with a full `labels` array,
explicit `supports`, `'has_archive' => true`, `'rewrite' => ['slug' => 'books']`,
and `'show_in_rest' => true`.
   - Verify: The type appears in the admin menu and `/wp/v2/acme_book` responds.
3. In `register_activation_hook(__FILE__, ...)` call the same registration
callback and then `flush_rewrite_rules()` so the new permalinks resolve.
   - Verify: A freshly created book's single URL loads instead of returning 404.
