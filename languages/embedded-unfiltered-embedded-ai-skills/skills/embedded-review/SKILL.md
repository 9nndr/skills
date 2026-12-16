---
name: embedded-review
description: "Review existing embedded code or patches for concrete regressions in hardware behavior, timing, concurrency, memory, persistence and recovery."
---

# Embedded review

Use to produce prioritized findings on a defined firmware change. Use system design review for architecture or requirements review with no code boundary.

## Inputs

Obtain the change and baseline, target variants, relevant requirements, toolchain settings and tests. Read call sites, build flags and interrupt/task context before assessing behavior.

## Review workflow

1. Trace changed behavior from normal entry points and through init, steady state, failure and teardown. Compare changed public API, binary layout, persistent format and reset defaults to existing callers and deployed data.
2. Check timing, ISR safety, queue bounds, ownership, stack, alignment, DMA/cache and target register semantics where affected. Look for partial writes, repeated retries, concurrent calls and error paths that leave a peripheral active.
3. Verify each potential finding against code and applicable hardware evidence. Explain the triggering condition, impact and affected targets. Rank findings by consequence and how readily the trigger arises.
4. When evidence is incomplete, record what would confirm the risk and the quickest safe verification. Keep an estimate separate from an observed regression.

## Evidence and output

Return actionable findings first with file and line, impact and a focused correction or check. State the reviewed scope, achieved L0–L5 and qualification gaps. If findings are absent, summarize reviewed behavior and residual risk.

For example, a queue send from an ISR may regress latency if the replacement can block. Trace the exact execution context and configured API contract before assigning severity.
