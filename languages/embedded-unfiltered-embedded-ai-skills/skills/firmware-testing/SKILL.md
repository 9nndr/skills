---
name: firmware-testing
description: "Define or implement firmware tests across host mocks, simulator, target software and hardware-in-the-loop, with requirements traceability, timing and fault injection coverage."
---

# Firmware Testing

## Partition coverage by evidence

Get the behavior contract, build matrix, test seams, target execution model, available simulators or fixtures, and objective pass thresholds. Classify each requirement by the environment able to observe it.

## Build the minimum credible test

1. Verify deterministic state transitions and parsing on the host with controlled time, fixed seeds and observed outputs. Stub hardware boundaries with contracts derived from the target driver or datasheet. Make relevant differences between host and target types, alignment and concurrency explicit.
2. Use simulator or target instrumentation where task, ISR, DMA or startup semantics matter. Schedule races via test controls where possible. Capture reset/boot IDs and event order so a reboot cannot look like a passed case.
3. Allocate bench coverage for electrical, peripheral, timing and power behavior. Isolate hazardous outputs, use resettable fixtures, verify device identity and artifact hash, and define timeout, cleanup and evidence capture for interrupted tests.
4. Record expected outcome before execution. Keep retries visible and distinguish flaky infrastructure, transient behavior and product failures. Record capability gaps in fixtures or emulation.

## Verify and deliver

For a serial frame decoder, test malformed lengths, truncated frames, timeouts and rollover with a controlled clock. Reserve delayed ISR delivery and DMA cache visibility for the target path. Return a requirement-to-test matrix and actual results with artifact IDs and L0–L5 levels. Report coverage limitations explicitly.
