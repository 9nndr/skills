---
name: esp32-development
description: "Build, configure or diagnose ESP32 firmware where ESP-IDF targets, components, partitions, task affinity, watchdogs or radio and sleep modes drive decisions."
---

# ESP32 development

Use for ESP-IDF integration and SoC-specific behavior. A generic RTOS or radio issue may need only its domain workflow when ESP-IDF behavior is established.

## Establish target identity

Confirm ESP32 SoC, silicon revision, module and board revisions, flash/PSRAM configuration, ESP-IDF release/commit and components, target compiler/version, app and bootloader versions and current partition table. Verify APIs against the selected IDF release. Keep device-specific decisions conditional until verified.

## Workflow

1. Inspect configured target, component manifests and pinned dependencies, sdkconfig defaults and overrides, generated partition data and linker placements. Confirm that target and board differences are explicit rather than inferred from the product name.
2. Review task core affinity as applicable, ISR context, shared locks and allocation capabilities. Verify execution and data placement constraints for any interrupt expected to run while flash access is suspended. Confirm memory capability and alignment before using PSRAM or DMA.
3. For watchdog reports, collect exact reset reason, affected task/core, timestamps and a backtrace symbolized against the running ELF. Compare interrupt starvation, long critical sections and missing task progress using the configured watchdog semantics. Keep bounds on retry and reset loops.
4. Check partition and boot compatibility, wake source and retained state, and radio coexistence as relevant. Verify on the exact module and firmware with a recoverable flashing plan.

## Evidence and output

Deliver the configuration or change, rationale and exact build/test evidence with achieved L0–L5. For example, correlate an ESP32 watchdog report with scheduling trace across a flash write before choosing a shorter critical section or relocating work.
