---
name: engineering-calculators
description: "Calculate embedded timer, PWM, UART, ADC, bus, buffering and power budgets, or compare firmware size and CRC from local artifacts. Use for reproducible calculations with explicit units and peripheral assumptions."
---

# Engineering calculators

Use for traceable numeric estimates and local artifact measurements. Collect the peripheral clock at the configured clock-tree point, known register limits, bit or byte units, workload and operating conditions. Identify which inputs came from hardware measurements, vendor documentation, or estimates.

1. Choose the calculation and confirm its model in [calculator models](references/calculator-models.md). Run `python3 <skill-directory>/scripts/calculate.py --help` and the command's help. Supply known inputs and preserve the invocation with its JSON output.
2. Compare the result to the actual register field, tolerance, headroom, and worst-case deadline. Include clock tolerance in any baud margin and apply battery derating separately from the period-average current calculation. Use explicit framing assumptions for bus throughput.
3. Recalculate at meaningful extremes. Check power results against measured current traces, timer and transport results against a capture, and size deltas against the linker map and load regions.

For example, a 48 MHz timer with 16-bit ARR can achieve 1 kHz using prescaler 0 and ARR 47999 under the edge-aligned model. Check timer-specific clock multiplication, preload and update semantics before producing register writes.

Report inputs, units, selected model, exact command, result, acceptance margin and limits. Classify the budget as estimated or calculated, and report the achieved L0–L5 verification level with evidence, gaps and residual risks. Derive electrical thresholds, register layouts, flash occupancy and physical performance from the actual target evidence. Use device-specific analysis for register encodings, bus electrical limits, power transients, or qualification. Use the binary checksum for identity checks and follow the update format's authenticated integrity requirements for release artifacts.
