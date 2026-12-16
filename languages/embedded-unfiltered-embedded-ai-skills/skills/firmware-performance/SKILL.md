---
name: firmware-performance
description: "Measure and improve embedded latency, jitter, CPU cost, DMA or cache overhead and throughput against explicit deadlines and workloads."
---

# Firmware performance

Use for timing, utilization or throughput constraints. Use power optimization when energy per cycle or sleep residency is the main acceptance criterion.

## Inputs

Get deadlines, clocks and power modes, workload and bursts, sample definitions, baseline image and options, and supported counters, trace or GPIO capture tools.

## Workflow

1. Define measurement points at actual interfaces. Distinguish interrupt arrival, handler entry, task wake and operation completion. Quantify instrumentation overhead, sampling bias and counter wrap. State if a cycle counter stops during sleep or debugging.
2. Baseline under representative and stressful conditions. Report tail latency and jitter with sample counts and settings. Treat an observed maximum as empirical evidence. Check contention, ISR nesting, cache misses, alignment, DMA setup, copies and external bus limits.
3. Select one bottleneck with evidence. Compare optimization options against RAM, power and maintainability. When batching or DMA improves throughput, recheck deadline, queue dwell, and CPU overhead for small transfers.
4. Rerun baseline and changed firmware under equivalent conditions. Test capacity and timing under simultaneous worst-case loads and error recovery.

For exported measurements, run [trace-stats.py](scripts/trace-stats.py), for example `latency /path/latency.csv --json`. Use [trace formats](references/trace-formats.md) for sequence-loss and payload-throughput analysis.

## Evidence and output

Provide timing or throughput deltas with measured/calculated/estimated labels, acceptance limits and achieved L0–L5. State where statistical evidence leaves a hard deadline unproven.

For example, compare doorbell-to-wire timing for short frames before and after enabling DMA, including setup, cache operations and completion interrupts.
