---
name: material3-design-system
description: "Use when creating or auditing Material 3 themes, semantic tokens, typography, component variants and shared visual rules. A single content change without styling impact is outside this skill."
license: Apache-2.0
metadata:
  author: Raj
---

# Material 3 design system

Read the [working agreement](../../workflows/delivery.md)
and [focused guidance](../../guidelines/material3/theme.md) relative to the real directory of this
file. Resolve a symlinked skill directory first. If a reference is inaccessible, report the gap.

## Procedure

1. Compare actual usages and approved variants. Map product roles to Material color, type and shape
   roles before adding custom tokens.
2. Classify the request as theme, component default, reusable product behavior or feature-specific
   art. Avoid exposing product types from generic UI.
3. Resolve styles at the UI boundary. Preserve approved branding and user theme choices. Keep
   dynamic colors opt-in per product.

## Evidence

Inspect supported themes, text scales, pressed, focused, disabled and loading states. Check contrast
and document any unresolved token mismatch.
