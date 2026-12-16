---
parent-skill: security-jwt
purpose: anti-patterns
layer: 1
load-when: Agent needs to avoid known bad patterns
---
<!-- generated: do not edit — source: knowledge/atoms/symfony/security-jwt/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Anti-patterns: Symfony JWT Authentication

| Anti-pattern | Why it fails | Do instead |
| --- | --- | --- |
| Issuing long-lived access tokens to avoid refresh logic | A stateless JWT cannot be revoked before it expires, so a long TTL means a stolen<br>token stays valid for days with no way to cut it off. | Keep the access-token TTL short and add a revocable refresh token so long sessions<br>do not depend on a long-lived, unrevocable access token. |
| Accepting unsigned or client-chosen algorithms | Trusting the token's own algorithm header enables the classic `alg: none` and<br>RS256-to-HS256 confusion attacks, letting an attacker forge valid tokens. | Pin the verification algorithm in bundle config (e.g. RS256) and reject any token<br>whose signature does not verify under that fixed algorithm. |
| Storing secrets or PII in the JWT payload | The payload is only base64-encoded, not encrypted, so anyone who intercepts or<br>decodes the token can read every claim in it. | Keep the payload to a stable identity and non-sensitive claims (roles, tenant);<br>look up anything sensitive server-side by the identity claim. |
