---
name: memory-optimization
description: "Reduce or bound firmware flash, RAM, stack, heap and fragmentation costs using linker maps, allocation lifetimes and target high-water evidence."
---

# Memory optimization

Use when capacity, peak memory or allocation determinism is the requirement. Use performance analysis for CPU latency or throughput unless memory behavior drives it.

## Inputs

Collect the unstripped image, linker map/script, target memory map and placement constraints, compiler configuration, workload, allocator evidence and stack diagnostics.

## Workflow

1. Identify memory regions and account for load and run addresses, initialized data, zero-init storage, no-init areas, reserved boot/OTA slots, stacks, heaps and DMA buffers. Include alignment, linker padding and any overlays. Compare maps with matching builds.
2. Attribute usage to sections and contributors. Identify which static and dynamic lifetimes overlap. Measure high-water marks under adverse concurrency and size peaks with headroom. Distinguish allocated stack, measured use and configured limits.
3. Improve the largest proven contributor first. Consider compact representations, buffer reuse with explicit ownership, alternate placement, linker garbage collection and allocation pools. Check DMA accessibility, cache coherence and the cost of code-size or precision changes.
4. Compare resource deltas under equivalent inputs and settings. Exercise allocation failure, fragmentation, nested interrupts and worst-case decode or update paths as applicable.

For an existing GNU map, GCC stack report or ELF, run the matching command in [memory-report.py](scripts/memory-report.py), for example `map /path/firmware.map --json`. Use [artifact formats](references/artifact-formats.md) when selecting a parser or interpreting its output.

## Evidence and output

Provide a per-region before/after budget, measured versus calculated or estimated values, acceptance margin and achieved L0–L5. A linker map can show static consumption, while runtime fragmentation and high-water usage require additional evidence.
