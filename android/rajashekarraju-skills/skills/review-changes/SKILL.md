---
name: review-changes
description: "Use when reviewing a diff, branch or implementation for correctness, scope, test gaps and standards compliance. A request solely to run a known check is outside this skill."
license: Apache-2.0
metadata:
  author: Raj
---

# Review changes

Read the [working agreement](../../workflows/delivery.md)
and [focused guidance](../../guidelines/testing/evidence.md) relative to the real directory of this
file. Resolve a symlinked skill directory first. If a reference is inaccessible, report the gap.

## Procedure

1. Establish the comparison base and requested scope. Inspect tracked, staged and relevant new files
   without staging anything. Separate pre-existing changes.
2. First compare behavior to acceptance criteria. Then inspect changed paths for contract,
   lifecycle, privacy, accessibility and test regressions. Trace each suspected defect to a caller.
3. Rank actionable findings by impact. Give file, line, triggering condition, consequence and
   smallest repair. Separate optional preferences. Review alone grants no edit authority.

## Evidence

Confirm each finding against actual source and available evidence. If clear, report no findings and
residual risks. Identify self-review explicitly.
