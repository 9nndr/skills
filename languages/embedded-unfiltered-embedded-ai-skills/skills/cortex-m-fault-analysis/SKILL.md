---
name: cortex-m-fault-analysis
description: "Analyze ARM Cortex-M HardFaults and configurable exceptions by decoding available status registers or correlating captured exception context with the matching firmware image."
---

# Cortex-M fault analysis

Decode implemented fault registers as soon as the core and captured values are known. Reliable address symbolization and source correlation require matching firmware artifacts and the runtime load layout. Keep causal conclusions provisional when evidence is missing. Use embedded debugging for resets with no established exception path.

## Inputs

Identify the exact Cortex-M core and extensions, MCU silicon and image ID. Collect the ELF/map and load or relocation address, live exception-return value, stack pointers, stacked words and fault status that the implementation provides. Capture reset cause and a report of earlier faults or watchdog activity.

## Workflow

1. Preserve original context before ordinary C prologue, peripheral reinit or status clearing. Verify the exception frame's address, alignment and readable RAM bounds before dereferencing.
2. Use the architecture-defined exception-return encoding for the identified core to distinguish originating context, stack selection and frame type. Account for applicable FPU lazy stacking, alignment padding or security state. See [frame and register checks](references/frame-checks.md) if context validity is unclear.
3. Resolve stacked addresses using the matching ELF, link and actual load layout. Inspect the PC neighborhood and relevant registers. Use valid fault addresses, stacking indicators and escalation flags to narrow hypotheses about invalid pointers, stack damage, access policy or bus errors.
4. Corroborate the earliest fault with memory ownership, alignment, MPU permissions or hardware bus evidence. Exercise the triggering condition plus a regression on the exact build and hardware when possible.

With a supplied M3/M4/M7 fault snapshot, run [fault-registers.py](scripts/fault-registers.py), for example `--core cortex-m4 --cfsr 0x8200 --hfsr 0x40000000 --json`. See [decoder limits](references/register-decoding.md) for ambiguous or optional bits.

## Evidence and output

Deliver a raw and decoded record, symbolized instruction and source locations, confidence and reproduction or capture gaps. Report achieved L0–L5. For example, an imprecise store fault can surface after the initiating instruction, so gather preceding writes and platform bus evidence.
