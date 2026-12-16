---
name: embedded-architecture
description: "Design embedded firmware architecture and define task, interrupt, driver, power and persistence boundaries against hardware and resource constraints."
---

# Embedded architecture

Apply when choosing subsystem boundaries or execution models. For local edits to an established driver, use the existing architecture and focus on its hardware contract.

## Inputs

Collect board variants, boot path, use cases, interfaces, timing and power envelopes, fault model, and CPU, RAM, flash and storage budgets. Identify each requirement's owner and provenance.

## Design workflow

1. Draw the control and data paths from reset through steady state and recovery. Assign one owner for each peripheral, persistent record and mutable buffer. Define ownership transfer across task, interrupt and DMA contexts.
2. Put deadlines, burst rates and service times on the paths. Put queue capacity, backpressure, drop policy and timeout behavior on every asynchronous boundary. Compare superloop, event loop and RTOS designs against measured or bounded demand and integration complexity.
3. Size resources for concurrent worst cases with reserve and explicit allocation lifetimes. Use bounded static allocation where determinism matters. Document allocator lifetime, failure behavior and fragmentation exposure when heap use is justified.
4. Trace brownout, reset, storage failure and update interruption through the design. Establish safe pin and actuator state from reset until valid operation. Define degraded modes, progress signals and recovery ownership.

## Evidence and output

Deliver a component and execution-context diagram, interface contracts, budgets with measured/calculated/estimated labels, design decisions and acceptance checks. Use the highest evidenced L0–L5 per claim and identify assumptions that require bench validation.

For example, a battery logger can use a bounded ISR-to-consumer queue whose sizing accounts for the longest storage stall. A declared overflow policy and quantified event-loss limit make the tradeoff testable.
