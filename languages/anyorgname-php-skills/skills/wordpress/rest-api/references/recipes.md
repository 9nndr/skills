---
parent-skill: rest-api
purpose: recipes
layer: 2
load-when: Agent follows a step-by-step procedure within the skill
---
<!-- generated: do not edit — source: knowledge/atoms/wordpress/rest-api/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Recipes: WordPress REST API

## Recipe: Authenticate Client

1. Enqueue your script and `wp_localize_script` a value from
`wp_create_nonce('wp_rest')` so front-end JavaScript can read the nonce.
   - Verify: The localized settings object exposes a nonce string in the page.
2. In the fetch call set the `X-WP-Nonce` header to the localized nonce and send
credentials so the auth cookie accompanies the request.
   - Verify: The logged-in request authenticates and no longer returns 401 rest_cookie_invalid_nonce.

## Recipe: Create Endpoint

1. Hook `rest_api_init` and call `register_rest_route('acme/v1', '/books', [...])`
with the methods, callback, permission_callback, and args.
   - Verify: `GET /wp-json/acme/v1/books` resolves to the callback.
2. Set a `permission_callback` that checks the capability and define each argument
with type, required, sanitize_callback, and validate_callback.
   - Verify: Anonymous callers get 401/403 and invalid arguments return a WP_Error.
3. In the callback read params with `$request->get_param()`, do the work, and
return `new WP_REST_Response($data, 200)` or a WP_Error on failure.
   - Verify: A valid request returns JSON with status 200 and no stray output.
