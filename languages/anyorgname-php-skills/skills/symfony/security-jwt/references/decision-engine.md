---
parent-skill: security-jwt
purpose: decision-engine
layer: 1
load-when: Agent must choose between implementation approaches
---
<!-- generated: do not edit — source: knowledge/atoms/symfony/security-jwt/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Decision Engine: Symfony JWT Authentication

> Walk this engine before choosing an implementation path.

## Decision Tree

```text
How should clients authenticate against this API?
├── Long sessions that must stay revocable: → jwt plus refresh — short access-token TTL and a revocable refresh token
├── Stateless API for SPAs, mobile, or service-to-service: → stateless jwt — a stateless firewall with LexikJWTAuthenticationBundle
└── Server-rendered app, one trusted browser client: → session auth — use a stateful form_login firewall, not JWT
```

## Priority Matrix

| Rank | Option | Choose when | Avoid when |
| --- | --- | --- | --- |
| 1 | Built-in Lexik JWT authenticator | Standard bearer tokens in the Authorization header; default extraction is fine. | Tokens arrive in a cookie or custom header, or need extra claim validation. |
| 2 | Refresh-token bundle on top of Lexik | Sessions must outlive a short access token while staying revocable. | Tokens are short-lived and clients can simply re-authenticate. |
| 3 | Custom AbstractAuthenticator | The token lives in a non-standard place or needs bespoke claim checks. | The built-in authenticator plus an event listener already covers the need. |

## Decision Table

| Condition | Action | Verify |
| --- | --- | --- |
| The token is delivered in a cookie or a custom header rather than Authorization. | Configure a `token_extractor` on the bundle, or write a custom authenticator only if<br>extra claim checks are also needed. | Requests carrying the token in its custom location authenticate successfully. |
| The app must sign and verify tokens with an asymmetric key pair. | Generate an RS256 key pair, gitignore the private key, and load the passphrase from<br>`%env(JWT_PASSPHRASE)%`. | Tokens verify with the public key while the private key is absent from the repo. |
| Users should stay signed in for a long time but access must remain revocable. | Shorten `token_ttl` and add the refresh-token bundle with a longer refresh TTL and a<br>refresh route on the login firewall. | Revoking a refresh-token row stops that session from obtaining new access tokens. |
| An API is consumed by SPAs, mobile apps, or services that carry identity per request. | Configure a `stateless: true` firewall with `jwt: ~` and issue tokens from a<br>`json_login` route. | A request with a valid bearer token authenticates and no session cookie is set. |
| The login / token-issuing endpoint is exposed to the public internet. | Throttle it with the login rate limiter or an external rate limiter keyed by IP and<br>username. | Repeated failed logins from one source are blocked with HTTP 429. |
