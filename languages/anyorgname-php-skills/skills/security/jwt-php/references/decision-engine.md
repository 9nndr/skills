---
parent-skill: jwt-php
purpose: decision-engine
layer: 1
load-when: Agent must choose between implementation approaches
---
<!-- generated: do not edit — source: knowledge/atoms/security/jwt-php/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Decision Engine: JWT in PHP

> Walk this engine before choosing an implementation path.

## Decision Tree

```text
Who needs to sign tokens, who needs to verify them, and do you need instant revocation?
├── One service both signs and verifies: → Sign with HS256 using a strong shared secret pinned at verification.
├── You need immediate, per-token revocation: → Prefer opaque reference tokens with a server-side lookup instead of a self-contained JWT.
├── A different party must verify without minting tokens: → Sign with RS256 using a private key; distribute only the public key to verifiers.
└── A single first-party web app with a session store: → Use classic server-side sessions with a secure cookie rather than a JWT.
```

## Priority Matrix

| Rank | Option | Choose when | Avoid when |
| --- | --- | --- | --- |
| 1 | HS256 with a strong shared secret | The same trusted service both signs and verifies tokens and you can keep one<br>secret confidential — the simplest safe default. | A separate or untrusted party must verify tokens, since holding the HMAC secret<br>lets them forge tokens too. |
| 2 | RS256 with an RSA private/public key pair | Multiple or third-party services must verify tokens without being able to mint<br>them — distribute only the public key. | A single service owns both sides and does not need key distribution; HS256 is<br>simpler there. |
| 3 | Opaque reference token with server-side lookup | Instant per-token revocation and central control outweigh the benefits of a<br>stateless, self-contained token. | You need stateless verification with no per-request database lookup and can<br>tolerate revocation only at expiry. |

## Decision Table

| Condition | Action | Verify |
| --- | --- | --- |
| Sessions must persist far longer than a safe access-token lifetime | Issue a short-lived access JWT plus a long-lived, server-stored refresh token,<br>and rotate the refresh token on each use. | Access tokens expire in minutes, and replaying an old refresh token invalidates<br>the token family. |
| You must invalidate a specific token on logout or compromise | Add a `jti` and check a blocklist (or per-user token version) on every request,<br>or switch to opaque reference tokens. | A revoked `jti` is rejected on the next request even though the token has not yet<br>expired. |
| Another or third-party service must verify tokens it cannot mint | Sign with RS256 using a private key and give verifiers only the public key<br>(e.g. via JWKS). | Verifiers hold only the public key, verification pins `RS256`, and they cannot<br>produce a valid token. |
| The same trusted service both issues and verifies tokens | Sign and verify with HS256 using a strong shared secret pinned explicitly at<br>decode time. | Verification pins `HS256`, rejects `alg=none`, and a token signed with a wrong<br>secret fails. |
| An incoming request carries a bearer JWT to authenticate | Verify the signature with a pinned algorithm and validate `exp`/`nbf` before<br>reading any claim; treat unverified payload bytes as untrusted input. | Claims are read only from the verified object, and an expired or tampered token is<br>rejected. |
