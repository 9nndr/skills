---
parent-skill: owasp-top-10-php
purpose: version-differences
layer: 3
load-when: Agent targets a specific PHP/framework version
---
<!-- generated: do not edit — source: knowledge/atoms/security/owasp-top-10-php/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Version Differences: OWASP Top 10 for PHP

## Notes

- **composer audit ships with Composer 2.4+** _(PHP >=7.4)_ — `composer audit` (for A06 vulnerable components) is built into Composer 2.4+; on
older Composer use `roave/security-advisories` or the standalone security checker
instead.
- **Argon2id is available for password_hash since PHP 7.3** _(PHP >=7.4)_ — `PASSWORD_ARGON2ID` is available to `password_hash()` from PHP 7.3 onward when PHP
is built with libsodium; `PASSWORD_DEFAULT` stays bcrypt across 7.4–8.4, so pin the
algorithm only if you specifically require argon2.
