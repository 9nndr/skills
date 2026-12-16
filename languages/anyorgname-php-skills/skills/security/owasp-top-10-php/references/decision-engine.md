---
parent-skill: owasp-top-10-php
purpose: decision-engine
layer: 1
load-when: Agent must choose between implementation approaches
---
<!-- generated: do not edit — source: knowledge/atoms/security/owasp-top-10-php/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Decision Engine: OWASP Top 10 for PHP

> Walk this engine before choosing an implementation path.

## Decision Tree

```text
What is the nature of the finding — access, data interpreted as code, weak crypto, or outbound requests?
├── A user can reach data or actions they should not: → A01 Broken Access Control — enforce server-side, object-level authorization and deny by default.
├── Sensitive data uses weak, missing, or misused cryptography: → A02 Cryptographic Failures — hash passwords with password_hash, use TLS, and encrypt with a vetted library.
├── User input is interpreted as SQL, HTML, or a command: → A03 Injection — parameterize queries, context-encode output, and keep input out of interpreters.
└── The server fetches a user-supplied URL: → A10 Server-Side Request Forgery — allow-list the host and reject private/metadata IP ranges.
```

## Priority Matrix

| Rank | Option | Choose when | Avoid when |
| --- | --- | --- | --- |
| 1 | A01 Broken Access Control mitigations | Any finding lets a user reach data or actions outside their permission — the most<br>common and highest-ranked OWASP risk, fix it first. | The issue is purely about how data is interpreted or encrypted rather than who may<br>access it. |
| 2 | A03 Injection mitigations | User input can be interpreted as SQL, HTML/JS, or a shell command — high impact and<br>usually straightforward to fix by parameterizing and encoding. | The data never crosses into an interpreter; the risk is access or configuration<br>instead. |
| 3 | A05/A06 configuration and component mitigations | You need broad, cheap risk reduction — hardening config, adding headers, and<br>patching dependencies protects many endpoints at once. | A specific high-impact access or injection flaw is still open; fix that before<br>broad sweeps. |

## Decision Table

| Condition | Action | Verify |
| --- | --- | --- |
| A feature retrieves a user-provided URL (webhook, image import, preview) | Classify as A10 SSRF; allow-list the scheme and host, resolve the IP and reject<br>private/loopback/metadata ranges, and disable redirects. | A URL resolving to `169.254.169.254` or `127.0.0.1` is rejected before any request<br>is made. |
| Changing an id in the URL or body returns another user's data | Classify as A01 Broken Access Control; add a server-side ownership/authorization<br>check on the object and deny by default. | A request for an id the user does not own returns 403, proven by a test. |
| The auth endpoint has no limit on failed attempts | Classify as A07 Identification and Authentication Failures; add rate limiting and<br>MFA, and hand throttling to the rate-limiting skill. | Repeated failed logins are throttled and locked out, and MFA is available for<br>sensitive accounts. |
| Request data is built into a SQL string or reflected into HTML | Classify as A03 Injection; use prepared statements for SQL and context-encode<br>output, and hand SQL cases to the SQL injection prevention skill. | A `' OR 1=1 --` payload returns no extra rows and reflected input renders as inert<br>text. |
| Credentials use MD5/SHA1, plaintext, or reversible encryption | Classify as A02 Cryptographic Failures; migrate to `password_hash()` and rehash on<br>next login, and enforce TLS for data in transit. | New hashes use bcrypt/argon2 and `password_verify()` authenticates existing users<br>after migration. |
