---
name: embedded-storage
description: "Design or diagnose flash, EEPROM, LittleFS and embedded storage when erase/program geometry, acknowledgement, atomicity, wear, synchronization or recovery matters."
---

# Embedded Storage

## Establish the persistence contract

Collect medium part/revision, driver and filesystem versions, geometry and alignment, cache/DMA behavior, concurrency model, power-hold time, retention and wear requirements. Identify which public operations promise durable success and which layers buffer writes.

## Trace a write through recovery

1. Trace application write through filesystem flush or sync, block-device callback, controller completion, medium busy state and error propagation. Check ready/busy timing, retry rules and return codes against the device manual.
2. Translate logical addresses into physical program and erase units, including partition offsets and reserved blocks. Compare filesystem block/cache/read/program configuration with the actual driver's implementation. Inspect coherence and bounds if DMA is used.
3. Define how a power failure between writes affects the valid generation. Use the storage stack's ordering and atomicity guarantees or explicit redundant metadata with version and integrity checking. Distinguish data integrity from authenticity and provide wear and capacity bounds.
4. Confirm thread ownership and locking rules. Preserve failing media and filesystem logs before formatting, mounting with repair, or running wear-heavy experiments.

## Verify and deliver

For LittleFS sync returning before data is durable, time the application response against underlying busy/flush behavior and check block-device callbacks. Cut power around write and sync boundaries on sacrificial media after software fault injection. Return the durability contract, error decisions, traces and recovery results with L0–L5 levels and verified geometry.
