---
name: hardware-analysis
description: "Analyze embedded schematics, board interfaces, power, reset, clocks and electrical margins when selecting components, preparing board integration or reviewing a hardware design."
---

# Hardware analysis

Use to evaluate hardware design and interface compatibility from board evidence. Use embedded debugging for an observed intermittent failure that needs time-correlated measurements.

## Inputs

Get schematic and PCB revisions, BOM variants, actual populated components, signal voltage domains, environmental limits and expected fixtures. Gather board bring-up records or sanitized captures if available.

## Analysis workflow

1. Follow supply rails, reset, clocks, strapping and programming paths to derive power-up conditions and safe default states. Check pin multiplexing, pull strength and external drivers during reset and low power.
2. Compare logic thresholds, load, drive strength and source/sink current over guaranteed corners. Consider contention, unpowered backfeed, return paths, surge protection and connector pinout. Derive timing margin with tolerance, probe and fixture effects.
3. Map alternate populations and variants to board IDs and firmware configuration. Identify real test points and parts requiring confirmation before manipulating a live unit.
4. Make a safe bench sequence from supply current limits through passive capture to controlled stimulation. Account for probe grounding, external voltages and actuator isolation before energizing a fixture.

## Evidence and output

Return annotated nets or a concise design assessment with calculation inputs, margin and test observables. Report achieved L0–L5 and separate expected from measured behavior. Use actual signal integrity measurements when margins depend on routing and loading.

For example, an open-drain IRQ can remain asserted during target reset if its peripheral is powered independently. Evaluate pull-up rail, level thresholds and high-impedance reset behavior.
