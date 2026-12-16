---
name: audit-security-review
description: >-
  Security audit review: a curated bundle of 5 skills. Use when building or reviewing a
  audit project of this shape.
license: MIT
metadata:
  type: solution-recipe
  version: "1.0.0"
  status: stable
  skills-required: [audit/security, audit/php, security/owasp-top-10-php, security/sql-injection-prevention, testing/security-testing]
---

<!-- generated: source recipes/audit-security-review/recipe.yaml — do not edit -->

# Security audit review

## Bundled skills (load in order)

1. **audit/php** — PHP scan
2. **audit/security** — Security scan
3. **security/owasp-top-10-php** — OWASP mitigations
4. **security/sql-injection-prevention** — Injection defense
5. **testing/security-testing** — Security tests

## Production checklist

- [ ] All 5 bundled skills reviewed
- [ ] Load order respects prerequisites
- [ ] Tests cover the critical path
