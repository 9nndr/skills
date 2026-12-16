---
name: bitrix-audit
description: >-
  Bitrix enterprise audit: a curated bundle of 4 skills. Use when building or reviewing a
  bitrix project of this shape.
license: MIT
metadata:
  type: solution-recipe
  version: "1.0.0"
  status: stable
  skills-required: [audit/bitrix, audit/performance, bitrix/kernel-main-module, bitrix/cache-layers]
---

<!-- generated: source recipes/bitrix-audit/recipe.yaml — do not edit -->

# Bitrix enterprise audit

## Bundled skills (load in order)

1. **audit/bitrix** — Bitrix scan
2. **audit/performance** — Perf scan
3. **bitrix/kernel-main-module** — Kernel remediation
4. **bitrix/cache-layers** — Cache remediation

## Production checklist

- [ ] All 4 bundled skills reviewed
- [ ] Load order respects prerequisites
- [ ] Tests cover the critical path
