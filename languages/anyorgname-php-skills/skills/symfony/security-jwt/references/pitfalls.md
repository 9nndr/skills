---
parent-skill: security-jwt
purpose: pitfalls
layer: 2
load-when: Agent hits a subtle bug or unexpected behavior
---
<!-- generated: do not edit — source: knowledge/atoms/symfony/security-jwt/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Pitfalls: Symfony JWT Authentication

## Token rejected due to server clock skew

A just-issued token can be rejected as "not yet valid" or "expired" when the issuer
and verifier clocks differ, because JWT `iat`/`exp` are compared against system time.

**Why:** JWT validity is time-based; even a few seconds of drift between machines pushes a
token outside its `nbf`/`exp` window.

**Fix:** Synchronize servers with NTP and configure a small `clock_skew` tolerance on the
bundle rather than widening the token TTL to hide the drift.

## Login path caught by the JWT firewall

Declaring the `api` firewall above a `login` firewall (or without a pattern that
excludes the login path) makes the token endpoint itself require a token, so nobody
can ever obtain one.

**Why:** Symfony matches the first firewall whose pattern fits the request, so a broad api
pattern swallows the login request before the login firewall runs.

**Fix:** Put a dedicated `login` firewall (with `json_login`) above the `api` firewall, or
scope the api firewall with `pattern: ^/api` and keep `/api/login_check` outside it.

## Missing or wrong user provider on the JWT firewall

If the firewall's user provider cannot load the user named in the token's identity
claim, authentication fails with "Username could not be found" even though the
signature is valid.

**Why:** After verifying the signature the bundle re-loads the user from the provider to
refresh roles; a missing or mismatched provider breaks that lookup.

**Fix:** Point the firewall at a `provider` whose identity field matches the token's
`user_id_claim` (e.g. email), and ensure the user still exists.
