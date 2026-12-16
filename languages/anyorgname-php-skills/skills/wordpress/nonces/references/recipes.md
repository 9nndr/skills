---
parent-skill: nonces
purpose: recipes
layer: 2
load-when: Agent follows a step-by-step procedure within the skill
---
<!-- generated: do not edit — source: knowledge/atoms/wordpress/nonces/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Recipes: WordPress Nonces

## Recipe: Protect Form

1. Inside the form call `wp_nonce_field('acme_save_book_' . $id, '_acme_nonce')`
to output a hidden nonce input for that specific action.
   - Verify: The rendered form contains a hidden `_acme_nonce` input.
2. At the top of the handler call
`check_admin_referer('acme_save_book_' . $id, '_acme_nonce')` (or wp_verify_nonce)
before touching any data.
   - Verify: A request with a missing or wrong nonce is rejected before the save runs.
3. After the nonce passes, confirm `current_user_can('edit_post', $id)` and
sanitize each field before saving.
   - Verify: An unprivileged user is blocked and stored values are sanitized.

## Recipe: Rest Nonce

1. Generate `wp_create_nonce('wp_rest')` and pass it to JavaScript with
wp_localize_script so the front end can read it.
   - Verify: The page exposes the wp_rest nonce to the enqueued script.
2. In the fetch call set the `X-WP-Nonce` header to the localized nonce and send
credentials so REST cookie authentication accepts the request.
   - Verify: The REST call authenticates instead of returning rest_cookie_invalid_nonce.
