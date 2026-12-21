---
name: compose-component-design
description: "Use when designing a reusable composable, reviewing modifier placement, public parameters, optional slots or component ownership. Screen-level business state or an isolated text edit is outside this skill."
license: Apache-2.0
metadata:
    author: Raj
---

# Compose component design

Read the [working agreement](../../workflows/delivery.md)
and [focused guidance](../../guidelines/compose/components.md) relative to the real directory of
this file. Resolve a symlinked skill directory first. If a reference is inaccessible, report the
gap.

## Procedure

1. Inspect representative callers where available and identify the visual invariants. Distinguish
   caller placement from internal padding and interaction targets.
2. Trace the caller modifier to each possible root. Review order of padding, clipping, input and
   semantics at the actual touch bounds.
3. Keep constrained labels and meaningful state parameters. Offer a slot for genuine
   caller-controlled content. Remove spacing with absent content. Preserve existing signatures
   unless authorized.

## Evidence

Render with and without optional content, long labels and caller sizing. Check focus, interaction
count and accessible name. Explain the concrete reason for each extraction.
