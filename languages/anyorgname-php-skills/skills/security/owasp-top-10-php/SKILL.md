---
name: owasp-top-10-php
description: >-
  Map the OWASP Top 10 (2021) to concrete PHP mitigations — broken access control, cryptographic
  failures, injection, insecure design, security misconfiguration, vulnerable components,
  authentication failures, integrity failures, logging failures, and SSRF. Use when the user wants
  to harden a PHP application against the common web risks the OWASP Top 10 covers, prioritizing
  which controls to add first; the user has a specific PHP weakness — access control, crypto,
  injection, SSRF, misconfiguration — and wants the matching OWASP Top 10 category and mitigation;
  the user wants a security review or audit of a PHP application against the OWASP Top 10, or asks
  which OWASP category a finding belongs to. Keywords: owasp, security, input, auth, access-control,
  injection, ssrf, cryptography, misconfiguration, audit.
license: MIT
metadata:
  author: php-skills/maintainers
  skillSchemaVersion: 2
  version: 1.0.0
  tier: '2'
  pack: security
  status: stable
  maturity: stable
  trust:
    score: 1
    label: production-ready
    policy: activate-freely
  lifecycle: active
  review-by: '2027-06-01'
  php: '>=7.4'
  php-max: '8.4'
  tags:
    - owasp
    - security
    - input
    - auth
    - access-control
    - injection
    - ssrf
    - cryptography
    - misconfiguration
    - audit
    - scope
    - password
  related:
    - audit/security
    - security/jwt-php
    - security/rate-limiting
    - security/sql-injection-prevention
    - wordpress/nonces
  quality:
    score: 100
    display: 100 / 100
    computed-at: deterministic
  contract:
    contractVersion: 1
    inputs: 0
    outputs: 1
    confidence: 0.9
    risk: medium
    produces:
      - security.owasp-reviewed
    requires: []
---

<!-- generated: do not edit — source: knowledge/atoms/security/owasp-top-10-php/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# OWASP Top 10 for PHP

## When to use

- The user wants to harden a PHP application against the common web risks the OWASP
Top 10 covers, prioritizing which controls to add first.
- The user has a specific PHP weakness — access control, crypto, injection, SSRF,
misconfiguration — and wants the matching OWASP Top 10 category and mitigation.
- The user wants a security review or audit of a PHP application against the OWASP
Top 10, or asks which OWASP category a finding belongs to.

## When NOT to use

- Do not use the OWASP Top 10 as the model for non-web concerns like binary
exploitation, or as a compliance checklist for standards such as PCI-DSS or
SOC 2 — it is a web-app risk awareness list, not an audit standard.
- Do not use this broad overview when you already know the exact issue is one
specific class (e.g. SQL injection or JWT handling) — go straight to the focused
skill for that class.

## Core guidance

- **A01 — Enforce access control server-side on every request** — For A01 Broken Access Control, check authorization on the server for every
protected action and object, deny by default, and never rely on hidden UI, a
client-sent role, or a guessable identifier to gate access.
- **A02 — Use vetted crypto and hash passwords with password_hash** — For A02 Cryptographic Failures, hash passwords with `password_hash()` (bcrypt or
argon2), encrypt data in transit with TLS and at rest with a vetted library like
Sodium, and never use MD5/SHA1 or hand-rolled crypto.
- **A03 — Parameterize queries and context-encode output** — For A03 Injection, use prepared statements for SQL, escape output per context
(`htmlspecialchars()` for HTML to stop XSS), avoid `shell_exec`/`eval` on user
input, and validate input against an allow-list.

## Decision Engine

> Walk this section before choosing an implementation path.

```text
What is the nature of the finding — access, data interpreted as code, weak crypto, or outbound requests?
├── A user can reach data or actions they should not: → A01 Broken Access Control — enforce server-side, object-level authorization and deny by default.
├── Sensitive data uses weak, missing, or misused cryptography: → A02 Cryptographic Failures — hash passwords with password_hash, use TLS, and encrypt with a vetted library.
├── User input is interpreted as SQL, HTML, or a command: → A03 Injection — parameterize queries, context-encode output, and keep input out of interpreters.
└── The server fetches a user-supplied URL: → A10 Server-Side Request Forgery — allow-list the host and reject private/metadata IP ranges.
```

**Full engine:** [references/decision-engine.md](references/decision-engine.md) — Decision Tree, Priority Matrix, Decision Table.

## Workflows

### Workflow: Harden Php Config

```text
Progress:
- [ ] Set `display_errors=Off` and `log_errors=On` in production, disable dangerous
functions you do not need, and remove sample/default files from the web root
- [ ] Add a Content-Security-Policy, HSTS, and `X-Content-Type-Options: nosniff`, and set
session cookies `Secure`, `HttpOnly`, and `SameSite`
- [ ] Run `composer audit` in CI to catch vulnerable packages, commit `composer.lock`,
and log auth and access-control failures to a monitored store with secrets redacted
```

1. Set `display_errors=Off` and `log_errors=On` in production, disable dangerous
functions you do not need, and remove sample/default files from the web root.
   - Verify: An induced error shows a generic page while details appear only in server logs
2. Add a Content-Security-Policy, HSTS, and `X-Content-Type-Options: nosniff`, and set
session cookies `Secure`, `HttpOnly`, and `SameSite`.
   - Verify: Response headers include the policies and cookies carry the secure flags
3. Run `composer audit` in CI to catch vulnerable packages, commit `composer.lock`,
and log auth and access-control failures to a monitored store with secrets redacted.
   - Verify: CI fails on a known-vulnerable dependency and a failed login appears in the logs

### Workflow: Owasp Review Pass

```text
Progress:
- [ ] List every route, form, API, file upload, and outbound request, and mark where
untrusted input crosses into the app — this is the attack surface to review
- [ ] For each entry point, check access control (A01), crypto (A02), injection (A03),
design (A04), config (A05), components (A06), auth (A07), integrity (A08), logging
(A09), and SSRF (A10), recording findings with their category
- [ ] Rank findings by exploitability and impact, fix broken access control and
injection first, and hand each finding to the focused skill (e.g
```

1. List every route, form, API, file upload, and outbound request, and mark where
untrusted input crosses into the app — this is the attack surface to review.
   - Verify: Each entry point has an owner and a note of what input it accepts
2. For each entry point, check access control (A01), crypto (A02), injection (A03),
design (A04), config (A05), components (A06), auth (A07), integrity (A08), logging
(A09), and SSRF (A10), recording findings with their category.
   - Verify: Every entry point has a pass/fail note against all ten categories
3. Rank findings by exploitability and impact, fix broken access control and
injection first, and hand each finding to the focused skill (e.g. SQL injection or
JWT) for the concrete remediation.
   - Verify: Each finding has a severity, an owner, and a linked remediation task

## Best practices

- For A05 Security Misconfiguration, set `display_errors=Off` in production, log
errors instead of showing them, remove default/sample files and unused features,
and send security headers (CSP, HSTS, X-Content-Type-Options)
- For A06 Vulnerable and Outdated Components, keep dependencies current, run
`composer audit` in CI, remove unused packages, and pin versions with a committed
`composer.lock`
- For A10 Server-Side Request Forgery, when fetching a user-supplied URL validate the
scheme and host against an allow-list, resolve and reject private/loopback/metadata
IP ranges, and disable redirects that could escape the allow-list

## Anti-patterns

| Anti-pattern | Why it fails | Do instead |
| --- | --- | --- |
| Storing passwords with MD5, SHA1, or a static salt | Fast hashes are trivially brute-forced with GPUs and rainbow tables, so a database<br>leak exposes every credential — a core A02 cryptographic failure. | Use `password_hash($password, PASSWORD_DEFAULT)` and verify with<br>`password_verify()`; rehash on login when `password_needs_rehash()` is true. |
| Not logging security events, or logging secrets | Missing logs make breaches invisible and slow response (A09 logging and monitoring<br>failures), while logging secrets creates a new sensitive-data exposure. | Log security-relevant events with enough context to alert and investigate, redact<br>secrets, and ship logs to a monitored, tamper-resistant store. |
| Calling unserialize on untrusted input | PHP object injection via `unserialize()` can trigger gadget chains that run code or<br>corrupt state — an A08 software and data integrity failure. | Use `json_decode()` for untrusted data; if `unserialize()` is unavoidable, restrict<br>it with `['allowed_classes' => false]` and verify a signature on the payload. |

See [references/anti-patterns.md](references/anti-patterns.md).

## Debugging

1. **Enforcing access control only in the UI** — Developers equate "the user cannot see it" with "the user cannot do it", but an
attacker crafts the request directly — the classic A01 broken access control. Fix: Enforce the authorization check in the controller/middleware for every protected
action and object, and add a test that a forbidden request returns 403.
2. **Validating an SSRF URL by string prefix only** — String checks validate the text, not the destination the server actually connects
to, so the request can still reach internal services — an A10 SSRF. Fix: Parse the URL, allow-list the scheme and host, resolve the IP and reject
private/loopback/link-local/metadata ranges, and disable following redirects.
3. **Leaving display_errors on in production** — A development setting carried into production turns every error into free
reconnaissance — an A05 security misconfiguration. Fix: Set `display_errors=Off` and `log_errors=On` in production, return a generic error
page, and route details to server-side logs only.

## Production checklist

- [ ] Every protected route and object has a server-side authorization check that denies
by default, with a test proving a forbidden or cross-tenant request returns 403.
- [ ] Production has `display_errors=Off`, security headers set, no default/sample files,
and CI runs `composer audit` with a committed `composer.lock`.
- [ ] All SQL uses prepared statements, all output is context-encoded (e.g.
`htmlspecialchars()`), and no user input reaches `eval`, `shell_exec`, or dynamic
includes.
- [ ] Auth and access-control failures are logged and alertable without leaking secrets,
and any user-driven outbound request validates the resolved host against an
allow-list.
- [ ] Passwords are stored with `password_hash()` (never MD5/SHA1), all traffic is over
TLS, and sensitive data at rest is encrypted with a vetted library.

## Version notes

- **composer audit ships with Composer 2.4+** (PHP >=7.4) — `composer audit` (for A06 vulnerable components) is built into Composer 2.4+; on
older Composer use `roave/security-advisories` or the standalone security checker
instead.
- **Argon2id is available for password_hash since PHP 7.3** (PHP >=7.4) — `PASSWORD_ARGON2ID` is available to `password_hash()` from PHP 7.3 onward when PHP
is built with libsodium; `PASSWORD_DEFAULT` stays bcrypt across 7.4–8.4, so pin the
algorithm only if you specifically require argon2.

## Security

- **Treat all external input as untrusted and layer controls** — Treat every request, header, cookie, upload, and third-party response as hostile
input, validate and encode it at each boundary, and layer controls so no single
category (access, injection, crypto) is the only line of defense.
- **Deny by default and fail closed across categories** — Default to denying access, rejecting input, and failing closed on errors — grant
access, accept input, or continue only after an explicit, verified check passes.

## Testing

- Activation and decision behavior are verified in `eval/scenarios/security/owasp-top-10-php.yaml`.

## Additional resources

- [references/anti-patterns.md](references/anti-patterns.md)
- [references/core.md](references/core.md)
- [references/decision-engine.md](references/decision-engine.md)
- [references/examples.md](references/examples.md)
- [references/pitfalls.md](references/pitfalls.md)
- [references/recipes.md](references/recipes.md)
- [references/security.md](references/security.md)
- [references/version-differences.md](references/version-differences.md)

## Knowledge graph

**Related:** [audit/security](../../audit/security/SKILL.md), [security/jwt-php](../../security/jwt-php/SKILL.md), [security/rate-limiting](../../security/rate-limiting/SKILL.md), [security/sql-injection-prevention](../../security/sql-injection-prevention/SKILL.md), [wordpress/nonces](../../wordpress/nonces/SKILL.md)  

<!-- graph-fragment: graph/fragments/security/owasp-top-10-php.yaml -->

## Skill contract

**Produces:** `security.owasp-reviewed`  
**Risk:** medium · **Confidence:** 0.9

<!-- contract-fragment: contracts/fragments/security/owasp-top-10-php.yaml -->
