---
parent-skill: security-jwt
purpose: recipes
layer: 2
load-when: Agent follows a step-by-step procedure within the skill
---
<!-- generated: do not edit — source: knowledge/atoms/symfony/security-jwt/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Recipes: Symfony JWT Authentication

## Recipe: Add Refresh Tokens

1. Require `gesdinet/jwt-refresh-token-bundle`, run its migration to create the
refresh-token table, and set a refresh `ttl` longer than the access-token TTL.
   - Verify: The refresh-token table exists and its TTL exceeds the access-token TTL
2. Register the `/api/token/refresh` route and allow it on the login (not the api)
firewall so a client can exchange a refresh token for a fresh access token without a
valid access token.
   - Verify: Posting a valid refresh token to the refresh route returns a new access token
3. Drop `token_ttl` to a few minutes now that refresh exists, then verify that
deleting a refresh-token row blocks further refreshes for that session.
   - Verify: An expired access token refreshes successfully until its refresh row is revoked

## Recipe: Setup Lexik Jwt

1. Require `lexik/jwt-authentication-bundle`, then run
`bin/console lexik:jwt:generate-keypair` to create the private/public keys under
`config/jwt/`.
   - Verify: The key files exist and the private key is listed in .gitignore
2. In `security.yaml`, add a `login` firewall with `json_login` pointing at a
`/api/login_check` route, then an `api` firewall with `pattern: ^/api`,
`stateless: true`, and `jwt: ~`.
   - Verify: A POST of valid credentials to the login route returns a token
3. Add an `access_control` rule requiring `IS_AUTHENTICATED_FULLY` on `^/api`, then
call a protected endpoint with `Authorization: Bearer <token>` to confirm access.
   - Verify: Requests without a token get 401 and requests with a valid token get 200
