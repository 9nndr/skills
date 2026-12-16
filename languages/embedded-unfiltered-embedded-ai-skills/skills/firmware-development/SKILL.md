---
name: firmware-development
description: "Implement a production firmware feature or behavior change across initialization, runtime, shutdown and recovery, using existing architecture and interfaces."
---

# Firmware development

Use to add or alter end-to-end firmware behavior. A single register-facing peripheral or component driver benefits from the driver-development workflow.

## Inputs

Identify target builds and board revisions, the expected behavior and timing, relevant interfaces, test entry points and release compatibility constraints. Read existing code paths and project rules before choosing the change boundary.

## Implementation workflow

1. Trace the current entry point and callers. Define normal, transient, timeout and terminal behavior, including what clients observe after retries, cancellation and reset.
2. Put external operations in explicit states with bounded work per activation. Use deadline-based timeouts, bounded queues and ownership handoffs. Select ISR-safe signaling and keep bus operations outside interrupt context where required.
3. Propagate actionable errors and keep logs bounded by timing and retention limits. Make retries safe for externally visible actions. On partial initialization, release resources in reverse dependency order and return hardware to its documented safe state.
4. Preserve configuration and stored-data compatibility across deployed versions or define migration and rollback behavior. Verify variants, concurrency, wraparound, exhausted resources, restart and peripheral loss where relevant.

## Evidence and output

Deliver the change, interface or state-transition notes, and checks driven by acceptance criteria. Include achieved L0–L5, evidence and limits. Host tests can exercise the state machine, while scheduling, DMA and electrical timing require target evidence.

For example, a nonblocking sensor poller can transition through command, conversion wait, read and backoff using explicit deadlines and a defined stale-data policy.
