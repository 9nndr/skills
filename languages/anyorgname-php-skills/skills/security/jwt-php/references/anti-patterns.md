---
parent-skill: jwt-php
purpose: anti-patterns
layer: 1
load-when: Agent needs to avoid known bad patterns
---
<!-- generated: do not edit — source: knowledge/atoms/security/jwt-php/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Anti-patterns: JWT in PHP

| Anti-pattern | Why it fails | Do instead |
| --- | --- | --- |
| Reading claims by base64-decoding without verifying | The payload is only base64url-encoded, not encrypted or trusted; reading it<br>unverified means acting on attacker-controlled data — a classic privilege<br>escalation. | Verify first with a library (`JWT::decode(...)`) and read claims only from the<br>returned, signature-checked object; treat raw payload bytes as untrusted. |
| Hardcoding the signing secret in source | Anyone with repository access — or anyone who finds the leaked repo — can mint<br>valid tokens, so the signature stops proving anything. | Load the secret from an environment variable or secret manager<br>(`$secret = getenv('JWT_SECRET');`) and rotate any secret that was ever committed. |
| Putting secrets or PII in the JWT payload | A signed JWT is readable by anyone who holds it — signing proves integrity, not<br>confidentiality — so any secret in the payload is effectively disclosed. | Keep claims minimal (subject id, roles, expiry); look up sensitive data<br>server-side by id, or use JWE encryption if the payload must be confidential. |
