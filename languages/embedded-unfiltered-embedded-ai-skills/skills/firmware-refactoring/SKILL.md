---
name: firmware-refactoring
description: "Restructure deployed embedded firmware while preserving external behavior, real-time constraints, binary interfaces and stored data across supported hardware variants."
---

# Firmware refactoring

Use for behavior-preserving restructuring when embedded contracts constrain the change. Use firmware development for intentional new behavior and record the two kinds of change distinctly when both are requested.

## Inputs

Gather baseline artifacts, entry points, public API and ABI, persistent formats and protocol messages, startup order, task/ISR context and timing and resource measurements.

## Refactoring workflow

1. Identify observable invariants and characterize them on supported variants. Capture golden bytes, error and recovery paths, and deadline and memory baselines where the change touches them.
2. Move one ownership or execution boundary at a time. Keep ISR critical sections, volatile and DMA sequences, allocator lifetime, callback context and linker-visible symbols stable unless independently justified.
3. Compare before and after using the same compiler, options, linker script, inputs and hardware. Include map section movement, stack usage and any change to hot-path instruction count or memory layout.
4. Trace legacy callers and stored artifacts through the normal upgrade and recovery paths. If equivalence requires target testing, leave the claim open until the test runs.

## Evidence and output

Show changed boundaries and measured deltas with achieved L0–L5 and residual risk. Present observable behavior changes for review rather than burying them in cleanup.

For example, extracting parser state into a struct can change padding if it is inadvertently persisted. Check serialization and migration with a known older image and retain independent wire encoding.
