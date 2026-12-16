---
name: php-modernization
description: >-
  Modernize a legacy PHP 7.4 codebase to PHP 8.x: run the migration workflow, adopt enums,
  readonly and typed properties, and lock in behavior with Pest tests. Use when upgrading
  language level on an existing project.
license: MIT
metadata:
  type: solution-recipe
  version: "1.0.0"
  status: stable
  skills-required: [php/migrate-php74-to-php80, php/typed-properties, php/enums, php/readonly-properties, testing/pest-basics]
---

<!-- generated: source recipes/php-modernization/recipe.yaml — do not edit -->

# PHP 7.4 → 8.x Modernization

## Bundled skills (load in order)

1. **testing/pest-basics** — Characterization tests before and after
2. **php/migrate-php74-to-php80** — Breaking-change migration workflow
3. **php/typed-properties** — Add explicit property types
4. **php/enums** — Replace magic constants with enums
5. **php/readonly-properties** — Immutability where it fits

## Integration wiring

- **testing/pest-basics + php/migrate-php74-to-php80** — Write characterization tests first; keep them green across the upgrade.
- **php/enums + php/readonly-properties** — Adopt enums and readonly only after tests pass on 8.x.

## Production checklist

- [ ] Characterization tests exist before refactoring
- [ ] CI runs on target PHP version
- [ ] No use of removed 7.x APIs
