---
parent-skill: nonces
purpose: pitfalls
layer: 2
load-when: Agent hits a subtle bug or unexpected behavior
---
<!-- generated: do not edit — source: knowledge/atoms/wordpress/nonces/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Pitfalls: WordPress Nonces

## Verification fails because the action strings differ

wp_verify_nonce keeps returning false even for fresh nonces because the action
string used to create the nonce does not exactly match the one used to verify.

**Why:** The nonce is a hash of the action, so any difference (a typo, a missing id
suffix, a different constant) produces a different, non-matching hash.

**Fix:** Use one shared constant or helper for the action string on both the create and
verify sides so they are always identical.

## Cached pages serve stale, already-expired nonces

Forms on a full-page-cached template ship a nonce that is already expired by
the time a visitor submits, so verification fails intermittently.

**Why:** Page caches store the HTML including the nonce, but the nonce's validity window
keeps advancing, so the served token can be older than its lifetime.

**Fix:** Exclude nonce-bearing pages from full-page caching, or fetch a fresh nonce at
submit time via a small uncached REST or AJAX request.

## Treating wp_verify_nonce as a simple boolean

Code that checks `if (wp_verify_nonce($n, $a))` treats the 1-versus-2 return
the same, losing the information that a nonce is in its second, about-to-expire
tick.

**Why:** wp_verify_nonce returns 1 for a fresh nonce, 2 for one in the last 12 hours of
its life, and false when invalid; both 1 and 2 are valid but callers sometimes
assume only true or false.

**Fix:** Treat any non-false return as valid, and use the 2 result if you want to warn
the user or refresh the nonce proactively.
