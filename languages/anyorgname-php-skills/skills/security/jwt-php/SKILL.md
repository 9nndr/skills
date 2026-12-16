---
name: jwt-php
description: >-
  Issue and verify JSON Web Tokens in PHP with firebase/php-jwt or lcobucci/jwt — HS256 vs RS256
  signing, exp/nbf/iat validation, refresh tokens, blocklist revocation, and defenses against
  alg=none, weak secrets, and missing expiry. Use when the user reviews or fixes JWT code for
  vulnerabilities such as `alg=none` acceptance, weak HMAC secrets, missing expiry, or unverified
  signatures; the user must choose a JWT signing algorithm — HS256 (shared secret) versus RS256
  (public/private key) — or configure signing keys for a PHP token; the user signs, issues, decodes,
  or verifies a JWT (JSON Web Token) in PHP for stateless authentication or API access. Keywords:
  jwt, auth, authentication, authorization, token, hs256, rs256, security, input.
license: MIT
metadata:
  author: php-skills/maintainers
  skillSchemaVersion: 2
  version: 1.0.0
  tier: '2'
  pack: security
  status: stable
  maturity: stable
  trust:
    score: 1
    label: production-ready
    policy: activate-freely
  lifecycle: active
  review-by: '2027-06-01'
  php: '>=7.4'
  php-max: '8.4'
  tags:
    - jwt
    - auth
    - authentication
    - authorization
    - token
    - hs256
    - rs256
    - security
    - input
    - revocation
    - session
    - signature
  related:
    - laravel/routing
    - security/owasp-top-10-php
    - symfony/security-jwt
    - wordpress/rest-api
  behavior:
    - ai-rules/strategy-no-untested-refactor
  quality:
    score: 100
    display: 100 / 100
    computed-at: deterministic
  contract:
    contractVersion: 1
    inputs: 1
    outputs: 1
    confidence: 0.9
    risk: high
    produces:
      - auth.jwt-configured
    requires:
      - http.api-routes-defined
---

<!-- generated: do not edit — source: knowledge/atoms/security/jwt-php/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# JWT in PHP

## When to use

- The user reviews or fixes JWT code for vulnerabilities such as `alg=none`
acceptance, weak HMAC secrets, missing expiry, or unverified signatures.
- The user must choose a JWT signing algorithm — HS256 (shared secret) versus
RS256 (public/private key) — or configure signing keys for a PHP token.
- The user signs, issues, decodes, or verifies a JWT (JSON Web Token) in PHP for
stateless authentication or API access.

## When NOT to use

- Do not use self-contained JWTs when you need immediate, per-token revocation and
central control — prefer opaque reference tokens looked up in a store instead.
- Do not reach for JWT when a first-party web app can use classic server-side
sessions with a secure cookie — sessions revoke instantly and avoid token
storage pitfalls.

## Core guidance

- **Pick HS256 for one trusted party, RS256 to share a public verifier** — Use HS256 (a shared HMAC secret) when the same trusted service both signs and
verifies; use RS256 (an RSA private/public key pair) when a separate party must
verify without being able to mint tokens.
- **Set and enforce exp, nbf, and iat claims** — Always set a short `exp` (expiry), and set `nbf` (not-before) and `iat`
(issued-at) when relevant; verification must reject expired or not-yet-valid
tokens, allowing only a small leeway for clock skew.
- **Always verify the signature against an explicit allow-list of algorithms** — Decode tokens only through a verifying call that checks the signature, and pass
the expected algorithm explicitly (`JWT::decode($jwt, new Key($key, 'HS256'))`);
never trust the `alg` field from the token header.

## Decision Engine

> Walk this section before choosing an implementation path.

```text
Who needs to sign tokens, who needs to verify them, and do you need instant revocation?
├── One service both signs and verifies: → Sign with HS256 using a strong shared secret pinned at verification.
├── You need immediate, per-token revocation: → Prefer opaque reference tokens with a server-side lookup instead of a self-contained JWT.
├── A different party must verify without minting tokens: → Sign with RS256 using a private key; distribute only the public key to verifiers.
└── A single first-party web app with a session store: → Use classic server-side sessions with a secure cookie rather than a JWT.
```

**Full engine:** [references/decision-engine.md](references/decision-engine.md) — Decision Tree, Priority Matrix, Decision Table.

## Workflows

### Workflow: Issue And Verify Hs256

```text
Progress:
- [ ] Read a 32-byte-plus secret from an environment variable
(`$secret = getenv('JWT_SECRET');`) and fail fast if it is missing or too short
- [ ] Build the claims with `iat`, a short `exp`, a subject, and a random `jti`, then
sign with `JWT::encode($claims, $secret, 'HS256')`
- [ ] Decode with `JWT::decode($jwt, new Key($secret, 'HS256'))` inside a try/catch,
then reject the token if its `jti` is on the blocklist
```

1. Read a 32-byte-plus secret from an environment variable
(`$secret = getenv('JWT_SECRET');`) and fail fast if it is missing or too short.
   - Verify: The app refuses to boot without a strong secret, and the secret is not in source control
2. Build the claims with `iat`, a short `exp`, a subject, and a random `jti`, then
sign with `JWT::encode($claims, $secret, 'HS256')`.
   - Verify: The decoded token shows a future `exp`, an `iat`, and a unique `jti`
3. Decode with `JWT::decode($jwt, new Key($secret, 'HS256'))` inside a try/catch,
then reject the token if its `jti` is on the blocklist.
   - Verify: An `alg=none` token, an expired token, and a revoked `jti` are all rejected

### Workflow: Rs256 With Refresh

```text
Progress:
- [ ] Create a 2048-bit-or-larger RSA key pair, keep the private key on the issuer only,
and publish the public key to verifiers (e.g
- [ ] Sign the access JWT with the private key using RS256 and a short `exp`, and issue
a separate long-lived refresh token whose id is stored server-side
- [ ] Verify access tokens with `new Key($publicKey, 'RS256')`; on refresh, rotate the
refresh token, invalidate the old id, and revoke the family if a used token is
replayed
```

1. Create a 2048-bit-or-larger RSA key pair, keep the private key on the issuer only,
and publish the public key to verifiers (e.g. via a JWKS endpoint or config).
   - Verify: Verifiers hold only the public key and cannot sign new tokens
2. Sign the access JWT with the private key using RS256 and a short `exp`, and issue
a separate long-lived refresh token whose id is stored server-side.
   - Verify: The access token expires in minutes and the refresh token id is recorded server-side
3. Verify access tokens with `new Key($publicKey, 'RS256')`; on refresh, rotate the
refresh token, invalidate the old id, and revoke the family if a used token is
replayed.
   - Verify: A replayed refresh token invalidates the whole family, and access tokens verify with only the public key

## Best practices

- Give each token a unique `jti` (JWT ID) and, when revocation matters, check
incoming tokens against a blocklist (keyed by `jti` or by a per-user token
version) with a TTL matching the token expiry
- Issue a short-lived access JWT (minutes) plus a long-lived refresh token stored
server-side; rotate the refresh token on every use and revoke the whole family
if a rotated token is replayed
- For HS256 use a high-entropy secret of at least 256 bits (e.g

## Anti-patterns

| Anti-pattern | Why it fails | Do instead |
| --- | --- | --- |
| Reading claims by base64-decoding without verifying | The payload is only base64url-encoded, not encrypted or trusted; reading it<br>unverified means acting on attacker-controlled data — a classic privilege<br>escalation. | Verify first with a library (`JWT::decode(...)`) and read claims only from the<br>returned, signature-checked object; treat raw payload bytes as untrusted. |
| Hardcoding the signing secret in source | Anyone with repository access — or anyone who finds the leaked repo — can mint<br>valid tokens, so the signature stops proving anything. | Load the secret from an environment variable or secret manager<br>(`$secret = getenv('JWT_SECRET');`) and rotate any secret that was ever committed. |
| Putting secrets or PII in the JWT payload | A signed JWT is readable by anyone who holds it — signing proves integrity, not<br>confidentiality — so any secret in the payload is effectively disclosed. | Keep claims minimal (subject id, roles, expiry); look up sensitive data<br>server-side by id, or use JWE encryption if the payload must be confidential. |

See [references/anti-patterns.md](references/anti-patterns.md).

## Debugging

1. **Accepting the alg=none unsigned token** — Early JWT libraries defaulted to reading `alg` from the header; developers assume
"the library checks the signature" without pinning the algorithm. Fix: Pass the expected algorithm to the decoder explicitly and reject `none`, e.g.
`JWT::decode($jwt, new Key($key, 'HS256'))`, and upgrade to a library version that
requires an explicit algorithm.
2. **RS256/HS256 algorithm-confusion with the public key** — The RSA public key is not secret; when the algorithm is not pinned, the verifier
reuses that public value as an HMAC key and cannot tell a forged token apart. Fix: Pin exactly one expected algorithm at verification time and never pass a set that
mixes symmetric and asymmetric families; use the public key only for RSA
verification.
3. **Ignoring clock skew when validating exp and nbf** — Small clock drift between issuer and verifier is normal; a knee-jerk fix of
turning off expiry validation removes the protection `exp` was there to provide. Fix: Set a small leeway (e.g. `JWT::$leeway = 60`) instead of disabling checks, and
synchronize server clocks with NTP so the leeway stays tight.

## Production checklist

- [ ] Every decode call pins the expected algorithm and rejects `none`; no code path
reads `alg` from the token header to decide how to verify.
- [ ] Issued tokens set a short `exp`, verification rejects expired tokens with a small
clock leeway, and there is a test proving an expired token is refused.
- [ ] Tokens carry a `jti` and there is a blocklist or token-version check so a specific
token or user session can be invalidated on logout or compromise.
- [ ] The HS256 secret is at least 256 bits of entropy (or the RSA key is 2048 bits+),
loaded from environment or a secret manager, and absent from version control.
- [ ] Tokens are only sent over HTTPS; in browsers they live in an HttpOnly, Secure,
SameSite cookie or memory rather than localStorage, and no secrets sit in the
payload.

## Version notes

- **firebase/php-jwt requires a Key object since v6** (PHP >=7.4) — firebase/php-jwt v6+ (PHP 7.4+) requires `JWT::decode($jwt, new Key($key, 'HS256'))`
with an explicit algorithm; the older `decode($jwt, $key, ['HS256'])` array form
was removed.
- **lcobucci/jwt 4.x needs PHP 7.4, 5.x needs PHP 8.1** (PHP >=7.4) — lcobucci/jwt 4.x runs on PHP 7.4+ and validates tokens through a constraint-based
`Validator`; version 5.x requires PHP 8.1+. Pick the line that matches your
runtime and always configure signature and time constraints.

## Security

- **Fail closed on any verification error** — Wrap decoding in a try/catch and treat every exception — bad signature, expired,
malformed, wrong algorithm — as authentication failure; never fall through to a
default-authenticated state.
- **Treat the payload as untrusted until verified** — The JWT payload is signed, not encrypted, and is fully attacker-readable and
attacker-supplied until the signature checks out — read claims only from the
verified result and never before verification.

## Testing

- Activation and decision behavior are verified in `eval/scenarios/security/jwt-php.yaml`.

## Additional resources

- [references/anti-patterns.md](references/anti-patterns.md)
- [references/core.md](references/core.md)
- [references/decision-engine.md](references/decision-engine.md)
- [references/examples.md](references/examples.md)
- [references/pitfalls.md](references/pitfalls.md)
- [references/recipes.md](references/recipes.md)
- [references/security.md](references/security.md)
- [references/version-differences.md](references/version-differences.md)

## Knowledge graph

**Related:** [laravel/routing](../../laravel/routing/SKILL.md), [security/owasp-top-10-php](../../security/owasp-top-10-php/SKILL.md), [symfony/security-jwt](../../symfony/security-jwt/SKILL.md), [wordpress/rest-api](../../wordpress/rest-api/SKILL.md)  
**Behavior constraints:** [ai-rules/strategy-no-untested-refactor](../../ai-rules/strategy-no-untested-refactor/SKILL.md)  

<!-- graph-fragment: graph/fragments/security/jwt-php.yaml -->

## Skill contract

**Produces:** `auth.jwt-configured`  
**Requires:** `http.api-routes-defined`  
**Risk:** high · **Confidence:** 0.9

<!-- contract-fragment: contracts/fragments/security/jwt-php.yaml -->
