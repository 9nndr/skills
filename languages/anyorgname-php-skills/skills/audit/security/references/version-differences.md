---
parent-skill: security
purpose: version-differences
layer: 3
load-when: Agent targets a specific PHP/framework version
---
<!-- generated: do not edit — source: knowledge/atoms/audit/security/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Version Differences: Security Audit

## Notes

- **Legacy hashing and removed crypto across PHP versions** _(PHP >=7.4)_ — Auditing PHP 7.4-8.4 should flag `md5`/`sha1` password hashing and mcrypt usage
(mcrypt was removed in 7.2) as findings, recommending `password_hash()` with a modern
algorithm; the default `PASSWORD_DEFAULT` remains bcrypt across this range.
