---
name: kotlin-api-design
description: "Use when designing or reviewing Kotlin signatures, type boundaries, public visibility, extension receivers, or caller compatibility. Formatting or branch cleanup with no caller impact is outside this skill."
license: Apache-2.0
metadata:
  author: Raj
---

# Kotlin API design

Read the [working agreement](../../workflows/delivery.md)
and [focused guidance](../../guidelines/kotlin/api-design.md) relative to the real directory of this
file. Resolve a symlinked skill directory first. If a reference is inaccessible, report the gap.

## Procedure

1. Read callers, tests and module exports. Write down valid inputs, observable outcomes, ownership
   and failure behavior.
2. Try a simpler signature against actual or expected calls. Look for interchangeable primitive
   arguments, meaningless wrappers or leaked SDK types.
3. Prefer the smallest compatible visibility. Check named arguments, Java callers, serialized
   representations and downstream implementations before proposing a contract change.

## Evidence

Compile affected consumers when available. Exercise invalid input and every meaningful closed
result. Describe any compatibility risk separately from style.
