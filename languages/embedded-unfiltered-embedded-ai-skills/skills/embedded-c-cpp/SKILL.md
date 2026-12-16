---
name: embedded-c-cpp
description: "Implement or inspect embedded C and C++ at the language level, including undefined behavior, integer widths, lifetime, ISR sharing, MMIO and DMA buffer contracts."
---

# Embedded C and C++

Use for correctness of language constructs and low-level interfaces. Use a platform workflow for register sequences and a firmware design workflow for whole-feature lifecycle.

## Inputs

Get the C/C++ dialect, compiler and target ABI, warnings policy, RTOS or interrupt context and ownership contracts. Confirm layout and endianness wherever bytes cross firmware, hardware or protocol boundaries.

## Implementation workflow

1. Validate external lengths before indexing, copying or allocating. Check arithmetic before it narrows or overflows. Use explicit-width types for serialized fields and encode from bytes when alignment or representation is uncertain.
2. Specify who creates, borrows and releases memory. Prefer bounded storage when deadlines require it. Derive stack and allocation limits from the worst legal workload and handle resource exhaustion deliberately.
3. Identify every shared variable and the contexts that use it. Use the platform's interrupt masking, atomics or synchronization according to its actual memory model. Use volatile for documented MMIO semantics. Establish separate guarantees for atomicity, ordering and DMA coherency.
4. Keep blocking out of ISR context. Verify that barriers, cache maintenance and alignment match platform requirements at each DMA ownership transfer. Avoid read-modify-write on write-one-to-clear or mixed-access registers without a documented safe sequence.

## Evidence and output

Provide the change, input and ownership contracts and relevant warnings, analysis, build or test evidence. Report achieved L0–L5 and target-specific gaps. Apply project coding rules and describe MISRA-inspired decisions without claiming formal compliance.

For example, decode a packed wire length from individual bytes, check it against available bytes, then construct a bounded view. Exercise zero length, maximum length and truncation before verifying the target transfer.
