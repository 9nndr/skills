---
parent-skill: jwt-php
purpose: core
layer: 2
load-when: Agent needs the mental model and key abstractions
---
<!-- generated: do not edit — source: knowledge/atoms/security/jwt-php/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Core guidance: JWT in PHP

## Add a jti blocklist when you need revocation

Give each token a unique `jti` (JWT ID) and, when revocation matters, check
incoming tokens against a blocklist (keyed by `jti` or by a per-user token
version) with a TTL matching the token expiry.

**Why:** Stateless JWTs cannot be revoked on their own; a `jti` blocklist restores the
ability to invalidate a specific token on logout or compromise while keeping the
store small via expiry-aligned TTLs.

## Keep access tokens short and rotate long-lived refresh tokens

Issue a short-lived access JWT (minutes) plus a long-lived refresh token stored
server-side; rotate the refresh token on every use and revoke the whole family
if a rotated token is replayed.

**Why:** Short access tokens limit exposure while refresh-token rotation gives you a
server-side control point to detect theft and cut off access without waiting for
the access token to expire.

## Use a strong secret or key and keep it out of code

For HS256 use a high-entropy secret of at least 256 bits (e.g. 32 random bytes);
for RS256 use a 2048-bit-or-larger key pair. Load secrets and keys from
environment or a secret manager, never from source control.

**Why:** A short or dictionary HMAC secret can be brute-forced offline from any captured
token, and a key committed to a repository is effectively public — either lets
an attacker forge valid tokens.
