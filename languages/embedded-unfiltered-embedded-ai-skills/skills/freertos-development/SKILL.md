---
name: freertos-development
description: "Design or implement FreeRTOS task, queue, mutex, notification, timer, memory and ISR integration against the selected kernel and port."
---

# FreeRTOS development

Use to add or adjust FreeRTOS integration. Use RTOS debugging for existing deadlocks, inversion or overflow where cause is still under investigation.

## Establish target identity

Confirm MCU/core and board revision, SDK or vendor fork, FreeRTOS kernel release/commit and port, compiler/version, application version and effective config. Verify whether a CMSIS-RTOS wrapper or SMP port changes semantics. Keep platform-specific decisions pending until confirmed.

## Workflow

1. Establish task priorities, release rates, deadlines, maximum blocking, preemption and any core affinity. Bound object ownership, lifetimes, stack and queue capacities. Use static allocation where deterministic lifetime or startup requirements justify it.
2. Choose primitives by semantics. Define shared-resource ownership and inheritance with mutexes; define token, event count or per-recipient data semantics for semaphores, queues or notifications. Specify bounded waits and the action on send failure.
3. For interrupts, check the actual port's priority representation and permitted API ceiling, use documented ISR APIs and the correct wake/yield path. Keep callbacks nonblocking when they run on a shared timer service.
4. Validate configured tick conversion, wraparound, stack units, priority policy and feature flags. Stress contention, full queues, priority inversion and nested interrupts on a target or report the missing verification explicitly.

## Evidence and output

Return task and resource contracts, priority and capacity rationale and achieved L0–L5. Report stack high-water units and load. For example, derive a producer queue depth from maximum burst and consumer stall and define backpressure before changing priorities.
