---
name: power-optimization
description: "Diagnose excess current and improve battery-powered firmware using current traces, operating-state residency, radio retries and board leakage evidence."
---

# Power optimization

Use for sleep current, energy per operation or battery lifetime. Use the performance workflow when optimizing CPU or latency is the requirement.

## Inputs

Identify board and firmware revisions, supply voltage and topology, battery characteristics, radio signal conditions, operating-state schedule, expected currents and current measurement range/bandwidth.

## Workflow

1. Measure at the relevant supply boundary. Record shunt or meter burden, bandwidth, device resets and supply droop. Isolate debugger, LEDs, regulators, sensors, pull-ups and external peripherals when they can dominate sleep.
2. Align current with firmware state, wake reason and radio activity. Integrate over representative complete cycles. Separate steady sleep leakage, wake costs, active current and retries or failed network attach.
3. Compare observed sleep retention and clock behavior with platform documentation. Look for peripheral or pin leakage, unintended wakes, stuck work and radio power tails. Check safe peripheral state and required wake sources before gating.
4. Quantify expected life using usable capacity or energy under load, voltage, temperature, cutoff, self-discharge and conversion losses. Recheck burst-current capability and latency after changes.

## Evidence and output

Give state durations, current and energy budget, achieved L0–L5 and sensitivity to uncertain inputs. Keep measured waveforms, calculations and lifetime estimates distinct.

For example, a strong-signal MQTT test can understate energy when deployed devices repeatedly attach at the coverage edge. Include a controlled weaker-signal case and bound reconnect attempts.
