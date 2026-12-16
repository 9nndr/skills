---
parent-skill: nonces
purpose: examples
layer: 2
load-when: Agent needs a concrete, contrastive code example
---
<!-- generated: do not edit — source: knowledge/atoms/wordpress/nonces/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Canonical Example: Protect a state-changing action with a nonce and capability check

_An admin form deletes a book; the request must be CSRF-protected, authorized, and its input sanitized._

## GOOD

```php version=8.1
// Render side
$url = wp_nonce_url(
    admin_url('admin-post.php?action=acme_delete_book&id=' . $id),
    'acme_delete_book_' . $id
);

// Handler side
add_action('admin_post_acme_delete_book', function (): void {
    $id = isset($_GET['id']) ? absint($_GET['id']) : 0;
    check_admin_referer('acme_delete_book_' . $id);   // CSRF: intent + freshness
    if (! current_user_can('delete_post', $id)) {     // authorization, separate
        wp_die('Not allowed', 403);
    }
    wp_delete_post($id, true);
    wp_safe_redirect(admin_url('edit.php?post_type=acme_book'));
    exit;
});
```

## Edge Cases

### REST call with the wp_rest nonce

_When: The action runs through a cookie-authenticated REST request_

```php version=8.1
// JS: fetch(url, { headers: { 'X-WP-Nonce': settings.nonce }, credentials: 'same-origin' })
// where settings.nonce came from wp_create_nonce('wp_rest')
```

## BAD

```php version=8.1
add_action('admin_post_acme_delete_book', function (): void {
    // no nonce check — request can be forged from another site
    // no capability check — any logged-in user can delete
    wp_delete_post((int) $_GET['id'], true);          // id used unsanitized
});
```

## WHY

The good handler verifies a per-object nonce with check_admin_referer to stop
CSRF, then enforces the delete_post capability, and sanitizes the id with
absint. The wrong handler omits both checks and trusts raw input, so it is
forgeable and lets any logged-in user delete any post.
