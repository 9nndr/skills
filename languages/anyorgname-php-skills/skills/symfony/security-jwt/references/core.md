---
parent-skill: security-jwt
purpose: core
layer: 2
load-when: Agent needs the mental model and key abstractions
---
<!-- generated: do not edit — source: knowledge/atoms/symfony/security-jwt/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Core guidance: Symfony JWT Authentication

## Write a custom authenticator only for non-standard tokens

Rely on the bundle's built-in JWT authenticator for standard bearer tokens; extend
`AbstractAuthenticator` (or an event subscriber) only when the token arrives in a
non-standard place or needs extra claim checks.

**Why:** The bundle handles extraction, verification, and error responses correctly; a
hand-rolled authenticator reintroduces those concerns and is easy to get wrong.

## Add only non-sensitive claims to the token payload

Enrich the payload with a `JWTCreatedEvent` listener to add claims such as roles or
a tenant id, but never put secrets or PII in the token, since the payload is
base64-encoded, not encrypted.

**Why:** A JWT payload is readable by anyone holding the token; treating it as a public,
signed claim set keeps sensitive data off the wire.

## Load signing keys and passphrase from env, not config

Point `lexik_jwt_authentication.secret_key` / `public_key` at key files and load the
`pass_phrase` from `%env(JWT_PASSPHRASE)%`, keeping the private key out of the repo
and the passphrase out of committed config.

**Why:** Signing keys are the root of trust for every issued token; a leaked private key lets
an attacker mint valid tokens, so keys and passphrase must live outside version
control.

## Keep access-token TTL short and pair with refresh tokens

Set a short `token_ttl` (minutes, not days) for access tokens and issue a separate,
longer-lived, revocable refresh token via a refresh-token bundle rather than
extending the access-token lifetime.

**Why:** A short access-token TTL limits the blast radius of a leaked token, while a
server-tracked refresh token restores the ability to revoke access that stateless
JWTs otherwise lack.
