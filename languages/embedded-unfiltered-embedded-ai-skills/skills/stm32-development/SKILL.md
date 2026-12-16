---
name: stm32-development
description: "Implement or bring up STM32 firmware with family-specific clocks, pin multiplexing, HAL or LL, startup, interrupts, DMA and low-power modes."
---

# STM32 development

Use when an STM32 family and toolchain affect implementation. Use driver development for a hardware abstraction or external device contract that is independent of STM32.

## Establish target identity

Confirm exact MCU and package, silicon and board revisions, Cube firmware package and CMSIS/HAL/LL versions, compiler/version, generator version when used, and application and bootloader image versions. Match headers, reference manual and errata. Keep device-specific choices pending when identity is ambiguous.

## Workflow

1. Locate the source of truth for pin, clock and peripheral setup. Check the actual peripheral kernel clock, alternate function, electrical configuration and active board routing. Preserve generated-code ownership and place changes in the designated regions or generator inputs.
2. Check startup file, vector table address, linker memory placement, option-byte assumptions and debug transport against the deployed boot chain. Evaluate exact IRQ, DMA request routing, DMAMUX, memory reachability and cache settings where implemented.
3. Verify the SDK version's transfer, abort and callback contracts. Ensure ISR priority supports any RTOS API used from callbacks. Validate peripheral/DMA flags and buffer handoffs against the selected reference manual and applicable errata.
4. Build the real variant. On authorized hardware, check reset/clock identity then test the relevant transfer, wakeup or recovery under normal and stressed timing. Keep a known-good recovery path before flashing.

## Evidence and output

Provide source configuration and resulting behavior, exact target identity, SDK references, achieved L0–L5 and open hardware checks. For example, before moving a DMA buffer for an STM32 variant, confirm both DMA reachability and CPU cache-line ownership for that memory region.
