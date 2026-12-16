---
parent-skill: owasp-top-10-php
purpose: anti-patterns
layer: 1
load-when: Agent needs to avoid known bad patterns
---
<!-- generated: do not edit — source: knowledge/atoms/security/owasp-top-10-php/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Anti-patterns: OWASP Top 10 for PHP

| Anti-pattern | Why it fails | Do instead |
| --- | --- | --- |
| Storing passwords with MD5, SHA1, or a static salt | Fast hashes are trivially brute-forced with GPUs and rainbow tables, so a database<br>leak exposes every credential — a core A02 cryptographic failure. | Use `password_hash($password, PASSWORD_DEFAULT)` and verify with<br>`password_verify()`; rehash on login when `password_needs_rehash()` is true. |
| Not logging security events, or logging secrets | Missing logs make breaches invisible and slow response (A09 logging and monitoring<br>failures), while logging secrets creates a new sensitive-data exposure. | Log security-relevant events with enough context to alert and investigate, redact<br>secrets, and ship logs to a monitored, tamper-resistant store. |
| Calling unserialize on untrusted input | PHP object injection via `unserialize()` can trigger gadget chains that run code or<br>corrupt state — an A08 software and data integrity failure. | Use `json_decode()` for untrusted data; if `unserialize()` is unavoidable, restrict<br>it with `['allowed_classes' => false]` and verify a signature on the payload. |
