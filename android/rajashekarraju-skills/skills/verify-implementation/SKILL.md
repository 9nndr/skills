---
name: verify-implementation
description: "Use when checking readiness, verifying a fix, selecting acceptance tests or auditing evidence before completion. Speculative advice without an implementation to verify is outside this skill."
license: Apache-2.0
metadata:
  author: Raj
---

# Verify implementation

Read the [working agreement](../../workflows/delivery.md)
and [focused guidance](../../guidelines/testing/evidence.md) relative to the real directory of this
file. Resolve a symlinked skill directory first. If a reference is inaccessible, report the gap.

Consult [platform lifetimes and storage](../../guidelines/android/runtime.md) when acceptance
depends on Android lifecycle, navigation, storage or platform interactions.

## Procedure

1. Map each acceptance claim to an observable check and exact revision, variant or artifact. Inspect
   documented commands and prerequisites first.
2. Run relevant safe checks. Capture exit status, test discovery and skipped cases. Distinguish
   missing prerequisites, baseline failures and new failures.
3. Resolve in-scope failures when implementation is authorized. For verification only, report
   failures without changing source. Repeat checks invalidated by later edits.

## Evidence

Give a status per unmet criterion. Separate build, emulator, hardware and release evidence. Report
limitations and never publish as part of verification.
