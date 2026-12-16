---
parent-skill: rest-api
purpose: pitfalls
layer: 2
load-when: Agent hits a subtle bug or unexpected behavior
---
<!-- generated: do not edit — source: knowledge/atoms/wordpress/rest-api/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Pitfalls: WordPress REST API

## Logged-in requests get 401 rest_cookie_invalid_nonce

A same-origin fetch from a logged-in user fails with 401 and
rest_cookie_invalid_nonce even though the user is authenticated.

**Why:** Cookie authentication only applies when the request carries a valid `wp_rest`
nonce; without the X-WP-Nonce header WordPress treats the caller as anonymous.

**Fix:** Localize the nonce with `wp_create_nonce('wp_rest')` (or wpApiSettings.nonce)
and send it in the `X-WP-Nonce` request header.

## doing_it_wrong notice for a missing permission_callback

Registering a route without a permission_callback logs a doing_it_wrong notice
and, on newer cores, the route is treated as misconfigured.

**Why:** Since WordPress 5.5 the permission_callback argument is required; omitting it is
a security and correctness bug, not a harmless default.

**Fix:** Add an explicit permission_callback — a capability check, an ownership check,
or `__return_true` only for an intentionally public read.

## Echoing output corrupts the JSON response

Printing or var_dumping inside a route callback injects text before the JSON,
producing an invalid response and parse errors on the client.

**Why:** REST serializes the returned value into the response body; anything echoed is
written first and breaks the JSON envelope.

**Fix:** Return a WP_REST_Response or WP_Error instead of echoing, and remove stray
debug output before shipping.
