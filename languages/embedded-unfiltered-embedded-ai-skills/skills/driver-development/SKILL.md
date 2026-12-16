---
name: driver-development
description: "Build or revise embedded peripheral and component drivers, including register setup, transactions, interrupt handling, polling and DMA ownership."
---

# Driver development

Use for a driver with a device-facing hardware or bus contract. For a generic protocol framing problem, focus on the framing and transport workflow.

## Inputs

Identify the MCU and peripheral part revisions, bus topology and electrical limits, clock and pin config, SDK/toolchain versions, errata, protocol timing and execution contexts.

## Implementation workflow

1. Define init, transfer, cancellation, timeout and teardown contracts. Account for power and reset dependencies, clock accuracy, register access modes and peripheral flag clearing.
2. Start with the smallest transfer that isolates startup from framing. Choose polling when early bring-up or short bounded transactions benefit, interrupts for sparse asynchronous events, or DMA when transfer size and timing justify setup and coherency cost.
3. Keep one owner per active request and define the transition between queue, device, completion and caller. Protect against double completion when timeout and IRQ race. Before reusing a buffer, confirm the device can no longer access it.
4. Verify bounds, alignment, FIFO thresholds, DMA widths and cache-line ownership. Capture failure evidence before reinitializing, and keep recovery bounded.

## Evidence and output

Deliver the driver contract, implementation and transaction/recovery verification. Report L0–L5 with observed waveforms or hardware loopback when available. Document device-specific assumptions that mocks cannot verify.

For example, verify SPI flash identity at a supported low clock before enabling DMA writes. Correlate chip select, clock mode, returned bytes and DMA completion with the same transaction.
