---
parent-skill: nonces
purpose: core
layer: 2
load-when: Agent needs the mental model and key abstractions
---
<!-- generated: do not edit — source: knowledge/atoms/wordpress/nonces/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Core guidance: WordPress Nonces

## Treat nonces as short-lived, not one-time tokens

Design for the default nonce lifetime of about 24 hours (two 12-hour ticks) and
do not assume a nonce is single-use; handle the case where a stale nonce fails
by re-rendering the form with a fresh one.

**Why:** WordPress nonces are time-window tokens, not per-use tokens, so they can be
reused within the window and will silently expire after it.

## Understand how nonces differ from classic CSRF tokens

Remember that a WordPress nonce is a hash of the action, the user, a session
token, and the time tick — not a random per-request token stored server-side —
so it is reusable within its window and is meaningless for logged-out users.

**Why:** Assuming nonce means a unique, single-use, server-stored CSRF token leads to
wrong expectations about reuse, storage, and anonymous requests.

## Always pair a nonce with a capability check

Combine nonce verification with a `current_user_can()` capability (and, where
relevant, an ownership) check; the nonce proves intent, the capability proves
permission.

**Why:** A valid nonce says the request came from the user's page, but only the
capability check decides whether that user may perform the action.

## Use the wp_rest nonce in the X-WP-Nonce header for REST

For cookie-authenticated REST calls create the nonce with
`wp_create_nonce('wp_rest')`, expose it to JavaScript, and send it in the
`X-WP-Nonce` request header.

**Why:** The REST cookie authentication handler looks specifically for the wp_rest
nonce in that header; the default admin-ajax action nonce does not apply.
