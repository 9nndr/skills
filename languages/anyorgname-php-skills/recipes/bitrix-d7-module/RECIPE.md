---
name: bitrix-d7-module
description: >-
  Bitrix D7 module: a curated bundle of 5 skills. Use when building or reviewing a bitrix
  project of this shape.
license: MIT
metadata:
  type: solution-recipe
  version: "1.0.0"
  status: stable
  skills-required: [bitrix/kernel-main-module, bitrix/d7-loader, bitrix/d7-orm-queries, bitrix/d7-events, bitrix/localization]
---

<!-- generated: source recipes/bitrix-d7-module/recipe.yaml — do not edit -->

# Bitrix D7 module

## Bundled skills (load in order)

1. **bitrix/kernel-main-module** — Kernel bootstrap
2. **bitrix/d7-loader** — Module loading
3. **bitrix/d7-orm-queries** — D7 ORM
4. **bitrix/d7-events** — Event handlers
5. **bitrix/localization** — Lang files

## Production checklist

- [ ] All 5 bundled skills reviewed
- [ ] Load order respects prerequisites
- [ ] Tests cover the critical path
