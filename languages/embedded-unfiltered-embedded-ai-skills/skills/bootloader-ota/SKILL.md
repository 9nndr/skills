---
name: bootloader-ota
description: "Design or verify bootloader handoff, image signing and compatibility checks, OTA install, trial boot, confirmation, recovery and rollback on embedded products."
---

# Bootloader OTA

## Establish the compatibility contract

Get actual MCU and board revision, flash geometry, partition map, bootloader version and settings, signing/trust policy, image format, transport, retained data schema, recovery path and reset behavior. Use the installed bootloader's documented state model.

## Trace state and persistence

1. Draw a boot/update state machine from download through verification, activation, trial boot, confirmation and fallback. Identify exact durable write order, torn-write detection and old/new bootability after each reset.
2. Verify signature, length, target identity and permitted version policy before activation. Check header/slot limits, erase alignment and address boundaries from the actual linker map and bootloader configuration. Preserve approved key and rollback policies.
3. Determine what qualifies as a healthy trial and which component persists confirmation. Budget time for health signals and differentiate a boot failure from a service unavailable off-device. Include recovery for data migrated by a newer application when an earlier image may boot again.
4. Analyze the handoff using startup code and platform rules for vectors, stack, pending interrupts, clocks, caches and any execution-security transition. Require a usable recovery route before destructive bench work.

## Verify and deliver

For rollback after a trial crash, test resets around each durable transition using the [update test matrix](references/update-test-matrix.md). Include corrupt, incompatible and incomplete artifacts using the authorized bench flow. Return the state diagram, compatibility decisions, observed boot and data outcomes, and achieved L0–L5 levels. Safe update claims depend on measured behavior across the supported hardware and recovery matrix.
