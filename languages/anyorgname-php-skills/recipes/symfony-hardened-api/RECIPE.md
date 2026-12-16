---
name: symfony-hardened-api
description: >-
  The symfony-api stack plus rich controller payload mapping and an automated security test
  suite. Use when a Symfony API must meet stricter security and input-validation bars.
license: MIT
metadata:
  type: solution-recipe
  version: "1.0.0"
  status: stable
  skills-required: [symfony/controller, testing/security-testing]
---

<!-- generated: source recipes/symfony-hardened-api/recipe.yaml — do not edit -->

# Hardened Symfony API

## Bundled skills (load in order)

1. **symfony/controller** — Typed request payload mapping and responses
2. **testing/security-testing** — Automated authz/injection/throttle tests

## Integration wiring

- **symfony/controller + testing/security-testing** — Assert input validation and 401/403/429 behavior on mapped payloads.

## Production checklist

- [ ] Inherits all symfony-api checks
- [ ] Payload mapping validates every field
- [ ] Security tests run in CI
