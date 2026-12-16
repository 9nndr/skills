---
name: nonces
description: >-
  Protect WordPress actions against CSRF with nonces — wp_create_nonce and wp_verify_nonce,
  check_admin_referer and check_ajax_referer, nonce lifetime, the REST X-WP-Nonce header, and where
  nonces differ from full CSRF tokens. Use when the user is building a form, link, or admin action
  in WordPress and needs to protect it against cross-site request forgery with a nonce; the user
  needs to pass a nonce to a WordPress REST or admin-ajax request, typically via the X-WP-Nonce
  header or a request field; the user needs to verify an incoming nonce with wp_verify_nonce,
  check_admin_referer, or check_ajax_referer before acting. Keywords: wordpress, nonces, nonce,
  csrf, security, wp-verify-nonce, check-admin-referer, x-wp-nonce.
license: MIT
metadata:
  author: php-skills/maintainers
  skillSchemaVersion: 2
  version: 1.0.0
  tier: '1'
  pack: wordpress
  status: stable
  maturity: stable
  trust:
    score: 1
    label: production-ready
    policy: activate-freely
  lifecycle: active
  review-by: '2027-06-01'
  php: '>=7.4'
  php-max: '8.3'
  tags:
    - wordpress
    - nonces
    - nonce
    - csrf
    - security
    - wp-verify-nonce
    - check-admin-referer
    - x-wp-nonce
    - capabilities
    - authorization
    - page-cache
    - action-string
  related:
    - security/owasp-top-10-php
    - wordpress/plugin-structure
  quality:
    score: 100
    display: 100 / 100
    computed-at: deterministic
---

<!-- generated: do not edit — source: knowledge/atoms/wordpress/nonces/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# WordPress Nonces

## When to use

- The user is building a form, link, or admin action in WordPress and needs to protect it against cross-site request forgery with a nonce.
- The user needs to pass a nonce to a WordPress REST or admin-ajax request, typically via the X-WP-Nonce header or a request field.
- The user needs to verify an incoming nonce with wp_verify_nonce, check_admin_referer, or check_ajax_referer before acting.

## When NOT to use

- Do not rely on a nonce to decide whether a user is allowed to do something; use a capability check with current_user_can.
- Do not add a nonce to a purely public, read-only GET that changes no state and needs no user session.

## Core guidance

- **Create nonces with a specific action string** — Generate a nonce with `wp_create_nonce('acme_delete_book_' . $id)` using a
specific, per-context action string, and emit form fields with
`wp_nonce_field()` or URLs with `wp_nonce_url()`.
- **Verify the nonce before any state change** — Call the matching verification (`wp_verify_nonce`, `check_admin_referer`, or
`check_ajax_referer`) with the same action at the very top of the handler,
before performing or committing any change.

## Quick recipe

1. Inside the form call `wp_nonce_field('acme_save_book_' . $id, '_acme_nonce')`
to output a hidden nonce input for that specific action. (verify: The rendered form contains a hidden `_acme_nonce` input.)
2. At the top of the handler call
`check_admin_referer('acme_save_book_' . $id, '_acme_nonce')` (or wp_verify_nonce)
before touching any data. (verify: A request with a missing or wrong nonce is rejected before the save runs.)
3. After the nonce passes, confirm `current_user_can('edit_post', $id)` and
sanitize each field before saving. (verify: An unprivileged user is blocked and stored values are sanitized.)

## Best practices

- Design for the default nonce lifetime of about 24 hours (two 12-hour ticks) and
do not assume a nonce is single-use; handle the case where a stale nonce fails
by re-rendering the form with a fresh one
- Remember that a WordPress nonce is a hash of the action, the user, a session
token, and the time tick — not a random per-request token stored server-side —
so it is reusable within its window and is meaningless for logged-out users
- Combine nonce verification with a `current_user_can()` capability (and, where
relevant, an ownership) check; the nonce proves intent, the capability proves
permission
- For cookie-authenticated REST calls create the nonce with
`wp_create_nonce('wp_rest')`, expose it to JavaScript, and send it in the
`X-WP-Nonce` request header

## Anti-patterns

| Anti-pattern | Why it fails | Do instead |
| --- | --- | --- |
| Reusing one generic nonce action everywhere | A shared action lets a nonce minted for a harmless action be replayed against a dangerous one, defeating per-action scoping. | Use a distinct, descriptive action per operation and include the object id where the action targets a specific record. |
| Using a nonce as the only access check | Any logged-in user can obtain a valid nonce for a page they can view, so a nonce-only gate lets under-privileged users perform actions meant for admins. | Add a current_user_can capability check (and ownership check where relevant) alongside the nonce verification. |
| Skipping input sanitization once the nonce passes | A valid nonce only proves request origin and intent; the payload is still attacker-influenced, so unsanitized values cause injection and stored XSS. | Sanitize every field with the right function (sanitize_text_field, absint, wp_kses) and escape on output, independently of nonce checks. |

See [references/anti-patterns.md](references/anti-patterns.md).

## Common mistakes

1. **Verification fails because the action strings differ** — wp_verify_nonce keeps returning false even for fresh nonces because the action
string used to create the nonce does not exactly match the one used to verify. Fix: Use one shared constant or helper for the action string on both the create and
verify sides so they are always identical.
2. **Cached pages serve stale, already-expired nonces** — Forms on a full-page-cached template ship a nonce that is already expired by
the time a visitor submits, so verification fails intermittently. Fix: Exclude nonce-bearing pages from full-page caching, or fetch a fresh nonce at
submit time via a small uncached REST or AJAX request.
3. **Treating wp_verify_nonce as a simple boolean** — Code that checks `if (wp_verify_nonce($n, $a))` treats the 1-versus-2 return
the same, losing the information that a nonce is in its second, about-to-expire
tick. Fix: Treat any non-false return as valid, and use the 2 result if you want to warn
the user or refresh the nonce proactively.

## Version notes

- **Nonce lifetime is filterable via nonce_life** (PHP >=7.4) — The default nonce lifetime is one day, implemented as two 12-hour ticks, and
has been adjustable through the `nonce_life` filter across all supported
WordPress versions; wp_verify_nonce has returned 1 or 2 for valid nonces since
WordPress 2.0.

## Security

- **A nonce is CSRF defense, not access control** — Verify a nonce to defend against CSRF on every state-changing request, but
always enforce authorization separately with a capability check and sanitize
the request data; a valid nonce alone must never authorize an action.

## Testing

- Activation and decision behavior are verified in `eval/scenarios/wordpress/nonces.yaml`.

## Additional resources

- [references/anti-patterns.md](references/anti-patterns.md)
- [references/core.md](references/core.md)
- [references/examples.md](references/examples.md)
- [references/pitfalls.md](references/pitfalls.md)
- [references/recipes.md](references/recipes.md)
- [references/version-differences.md](references/version-differences.md)

## Knowledge graph

**Related:** [security/owasp-top-10-php](../../security/owasp-top-10-php/SKILL.md), [wordpress/plugin-structure](../../wordpress/plugin-structure/SKILL.md)  

<!-- graph-fragment: graph/fragments/wordpress/nonces.yaml -->
