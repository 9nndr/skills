---
name: rtos-debugging
description: "Investigate RTOS hangs, deadlocks, priority inversion, missed wakeups, starvation, stack overflow or scheduler latency from task and interrupt evidence."
---

# RTOS debugging

Use for a scheduling or synchronization failure in deployed or test firmware. Use the RTOS development workflow when designing task relationships or porting an implementation.

## Inputs

Collect the exact kernel/port and config, image and ELF, task priorities and stack units, interrupt priorities, tick mode, event trace, and workload. Note debugger halts, tickless idle and core affinity when present.

## Investigation workflow

1. Snapshot task state, wait reason, owner and timeout simultaneously where possible. Construct a wait-for graph with resource and owner edges. A stable cycle supports deadlock, while unknown ownership must stay visible.
2. For timing failures, trace when the owner is ready, blocked or scheduled. A low-priority owner delayed by medium-priority work while a high-priority waiter remains blocked supports priority inversion. Check mutex inheritance, nested locking and hold times in the actual kernel.
3. For a suspected overflow, inspect stack bounds, watermark units and sentinel/guard evidence for tasks and interrupts. Account for interrupt nesting, exception frames, compiler optimization and architectures using a separate interrupt stack. Watermarks observed in one workload bound that observation only.
4. Inspect ISR priority legality, queue and notification return values, wake/yield paths and timeout wraparound. Reproduce with targeted contention, nested interrupts or fault injection in a safe test fixture.

With normalized counter deltas, run [task-stats.py](scripts/task-stats.py) with `/path/tasks.csv --elapsed-ticks 1000 --cores 1 --stack-unit words --json`. Check the [CSV contract](references/task-stats-format.md) before comparing ports or core counts.

## Evidence and output

Provide the relevant task timeline or wait-for graph, causal evidence, focused fix and worst-case verification. Report L0–L5 and limits of snapshot or trace fidelity. Avoid global priority changes without assessing latency elsewhere.
