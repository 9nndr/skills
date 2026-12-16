---
parent-skill: jwt-php
purpose: pitfalls
layer: 2
load-when: Agent hits a subtle bug or unexpected behavior
---
<!-- generated: do not edit — source: knowledge/atoms/security/jwt-php/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Pitfalls: JWT in PHP

## Accepting the alg=none unsigned token

A verifier that honors the token's own `alg` header will accept `alg=none`,
treating an unsigned token as valid and letting anyone forge claims.

**Why:** Early JWT libraries defaulted to reading `alg` from the header; developers assume
"the library checks the signature" without pinning the algorithm.

**Fix:** Pass the expected algorithm to the decoder explicitly and reject `none`, e.g.
`JWT::decode($jwt, new Key($key, 'HS256'))`, and upgrade to a library version that
requires an explicit algorithm.

## RS256/HS256 algorithm-confusion with the public key

If the server expects RS256 but the verifier accepts whatever `alg` the token
declares, an attacker signs a token with HS256 using the known RSA public key as
the HMAC secret, and it verifies.

**Why:** The RSA public key is not secret; when the algorithm is not pinned, the verifier
reuses that public value as an HMAC key and cannot tell a forged token apart.

**Fix:** Pin exactly one expected algorithm at verification time and never pass a set that
mixes symmetric and asymmetric families; use the public key only for RSA
verification.

## Ignoring clock skew when validating exp and nbf

Validating `exp`/`nbf` with zero tolerance across servers whose clocks differ
causes valid tokens to be rejected intermittently, prompting developers to
disable time checks entirely.

**Why:** Small clock drift between issuer and verifier is normal; a knee-jerk fix of
turning off expiry validation removes the protection `exp` was there to provide.

**Fix:** Set a small leeway (e.g. `JWT::$leeway = 60`) instead of disabling checks, and
synchronize server clocks with NTP so the leeway stays tight.
