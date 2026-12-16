---
parent-skill: security
purpose: decision-engine
layer: 1
load-when: Agent must choose between implementation approaches
---
<!-- generated: do not edit — source: knowledge/atoms/audit/security/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Decision Engine: Security Audit

> Walk this engine before choosing an implementation path.

## Decision Tree

```text
What is the dominant risk in the sampled code — untrusted input reaching a sink, a
committed secret, a missing CSRF or auth guard, or an insecure default?

├── a state-changing route lacks CSRF or authorization: → Raise an A01/A07 finding citing the route and handler, rate severity by whether the
endpoint is public, and link security/owasp-top-10-php for the guard.

├── the risk is an insecure default or weak crypto, not input: → Raise an A05 misconfiguration or A02 crypto finding citing the config or hashing
call, and recommend the secure default (for example password_hash, secure cookies).

├── user input reaches SQL, shell, or HTML unsanitized: → Raise an A03 injection AUD-SEC finding with the source-to-sink path as evidence and
remediation set to security/sql-injection-prevention or output encoding.

└── a live secret is committed to the repo or history: → Raise a high-severity credential-exposure finding, cite the location with the value
masked, and set remediation to rotate and revoke the credential.

```

## Priority Matrix

| Rank | Option | Choose when | Avoid when |
| --- | --- | --- | --- |
| 1 | Fix unauthenticated, publicly-exploitable injection first | Tainted input reaches a dangerous sink on a public, unauthenticated endpoint, so any<br>visitor can exploit it for data exfiltration or RCE. | The issue requires authenticated admin access or a hard-to-reach precondition, which<br>lowers its exploitability rank. |
| 2 | Rotate live committed secrets next | A real, currently-valid credential is in the repo or history and grants access to<br>production data or infrastructure. | The value is a placeholder or already-revoked test credential, which is not a live<br>exposure. |
| 3 | Address authenticated or hard-to-reach issues after | The vulnerability (stored XSS in admin, CSRF on a low-value action) requires a<br>logged-in user or a specific role, reducing blast radius. | The auth gate itself is broken or trivially bypassed, which promotes the issue back<br>toward the top of the ranking. |

## Decision Table

| Condition | Action | Verify |
| --- | --- | --- |
| A scan finds a real, live credential (API key, private key, DB password) in a tracked<br>file or git history, not a placeholder. | Raise a high-severity credential-exposure finding, cite the location with the value<br>masked, and set remediation to rotate and revoke the credential and scrub history. | The finding masks the value, cites path:line (and the commit), and remediation says<br>rotate rather than delete. |
| A request value ($_GET/$_POST/body) is concatenated or interpolated into a raw SQL<br>string, whereRaw, or mysqli_query without binding. | Raise an A03 injection AUD-SEC finding with the source-to-sink evidence, set severity<br>by whether the endpoint is authenticated, and link security/sql-injection-prevention. | The finding shows the tainted source and the raw-SQL sink at path:line, and a probe<br>payload alters the query result in a local reproduction. |
| A POST/PUT/DELETE route that changes state accepts requests without a CSRF token<br>check. | Raise an A01 CSRF AUD-SEC finding citing the route and handler, rate severity by the<br>action's impact, and link security/owasp-top-10-php for the token pattern. | The finding cites the route definition at path:line and a cross-site form submission<br>succeeds in a local reproduction. |
| User-controlled data is echoed into an HTML response without htmlspecialchars or the<br>templating engine's auto-escaping (for example raw echo or {!! !!}). | Raise an A03 XSS AUD-SEC finding citing the output site, rate severity by reflected<br>versus stored, and recommend context-aware output encoding. | The finding cites the echo/print at path:line and a script payload renders in the<br>browser in a local reproduction. |
| User passwords are stored using md5(), sha1(), or an unsalted fast hash instead of<br>password_hash(). | Raise an A02 cryptographic-failure finding citing the hashing call, and recommend<br>migrating to password_hash() with rehash-on-login. | The finding cites the md5/sha1 call at path:line and the storage column holds fast-hash<br>digests rather than a bcrypt/argon prefix. |
