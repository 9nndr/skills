---
name: embedded-debugging
description: "Investigate embedded and hardware-software failures using synchronized bench captures, fault records, reset evidence, exact binaries and peripheral state."
---

# Embedded debugging

Use when a firmware symptom could originate in hardware, synchronization, startup or a peripheral boundary. Apply any available systematic-debugging workflow for general hypothesis management. In a standalone session, record the expected and observed behavior, propose discriminating observations and alter one causal factor per experiment.

## Collect before changing the system

Get the exact board, image identity, options, ELF/map, symptom, reset cause, timing, reproduction conditions and comparable good units. Preserve volatile reset and peripheral status before boot, debug attach or reads can consume it. Use nonintrusive capture first when timing-sensitive behavior changes with debugger halt, optimization or logging.

## Investigate across boundaries

1. Map the event path and find the first boundary where observed behavior diverges. Correlate firmware markers, resets, supply rails, IRQ, DMA and wire events with one trigger or calibrated time bases. Use [capture guidance](references/capture.md) when acquiring bench evidence.
2. Separate electrical and protocol evidence from software interpretation. Compare a known-good capture at identical bus settings under the same load. Check whether instrumentation changed loading, watchdog behavior or scheduling.
3. Record each hypothesis, the observation that would distinguish it and an acceptance threshold before running the experiment. For a valid causal fix, reproduce under original conditions and rerun a stress or negative case.

## Evidence and output

Produce a time-aligned chronology, evidence-backed cause or remaining hypotheses, a minimal correction and acceptance evidence. Record achieved L0–L5, unavailable bench data and residual risk. Use the Cortex-M or RTOS investigation workflow for specific fault-frame or scheduling analysis.
