---
parent-skill: jwt-php
purpose: recipes
layer: 2
load-when: Agent follows a step-by-step procedure within the skill
---
<!-- generated: do not edit — source: knowledge/atoms/security/jwt-php/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Recipes: JWT in PHP

## Recipe: Issue And Verify Hs256

1. Read a 32-byte-plus secret from an environment variable
(`$secret = getenv('JWT_SECRET');`) and fail fast if it is missing or too short.
   - Verify: The app refuses to boot without a strong secret, and the secret is not in source control
2. Build the claims with `iat`, a short `exp`, a subject, and a random `jti`, then
sign with `JWT::encode($claims, $secret, 'HS256')`.
   - Verify: The decoded token shows a future `exp`, an `iat`, and a unique `jti`
3. Decode with `JWT::decode($jwt, new Key($secret, 'HS256'))` inside a try/catch,
then reject the token if its `jti` is on the blocklist.
   - Verify: An `alg=none` token, an expired token, and a revoked `jti` are all rejected

## Recipe: Rs256 With Refresh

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
