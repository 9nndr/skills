---
name: investigate-bug
description: "Use when reproducing a defect, diagnosing an unexpected result or delivering a scoped regression fix. A new feature with no failing behavior is outside this skill."
license: Apache-2.0
metadata:
  author: Raj
---

# Investigate a bug

Read the [working agreement](../../workflows/delivery.md)
and [focused guidance](../../guidelines/testing/evidence.md) relative to the real directory of this
file. Resolve a symlinked skill directory first. If a reference is inaccessible, report the gap.

## Procedure

1. Collect expected behavior, actual behavior, inputs, version and frequency. Separate user reports
   from reproduced observations.
2. Trace backward from the first incorrect output. Test a falsifiable hypothesis with a controlled
   change or focused observation. Preserve the pre-fix failure.
3. For diagnosis only, report the cause and uncertainty. When repair is authorized, fix the earliest
   faulty boundary and add regression coverage.

## Evidence

Replay the original case, one neighboring success and one failure path. If reproduction is
unavailable, explain what the substitute evidence establishes.
