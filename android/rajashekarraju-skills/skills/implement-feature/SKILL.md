---
name: implement-feature
description: "Use when delivering an approved feature across application layers, including integration, error paths and verification. Investigation-only or design-only requests is outside this skill."
license: Apache-2.0
metadata:
  author: Raj
---

# Implement a feature

Read the [working agreement](../../workflows/delivery.md)
and [focused guidance](../../guidelines/principles/architecture.md) relative to the real directory
of this file. Resolve a symlinked skill directory first. If a reference is inaccessible, report the
gap.

Consult [platform lifetimes and storage](../../guidelines/android/runtime.md) when Android
lifecycle, navigation, storage or platform interactions affect the feature.

## Procedure

1. Translate requirements into observable acceptance examples. Inspect the nearest approved feature
   and current changes. Resolve material unknowns before dependent work.
2. Trace the smallest complete path from intent through owner and storage to rendered outcome. Plan
   in conversation only when the sequence or risk warrants it.
3. Implement the complete path including relevant loading, failure, recovery, restoration and
   documentation. Use existing dependencies. Refactor only affected code.

## Evidence

Exercise the accepted behavior through the real integration boundary where available. Review the
full patch and check no unrelated work changed.
