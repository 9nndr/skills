---
name: implement-figma-design
description: "Use when translating supplied Figma frames, component variants, variables or approved screenshots into real Compose UI. An unrequested redesign or feature expansion is outside this skill."
license: Apache-2.0
metadata:
  author: Raj
---

# Implement a Figma design

Read the [working agreement](../../workflows/delivery.md)
and [focused guidance](../../guidelines/material3/figma.md) relative to the real directory of this
file. Resolve a symlinked skill directory first. If a reference is inaccessible, report the gap.

## Procedure

1. Identify authoritative frame IDs, state variants, dimensions and supplied assets. Separate
   inspectable values from visual estimates. Flag missing material behavior before inventing it.
2. Map tokens and existing components first. Derive resize rules from constraints. Reconcile system
   insets and platform-owned surfaces with the design.
3. Implement real content, semantics and callbacks. Keep domain decisions in the screen owner.
   Record material deviations and preserve unrelated art.

## Evidence

Compare matching states at the reference viewport, then long text and narrow windows. State exactly
which comparisons ran and which need design access.
