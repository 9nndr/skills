---
name: hardware-validation
description: "Plan or conduct physical validation of board and firmware combinations using calibrated fixtures, environmental corners, hardware-in-the-loop measurements, and requirement acceptance limits."
---

# Hardware Validation

## Prepare the bench

Collect approved board and BOM revisions, schematic and pin limits, firmware identity, instrument and fixture details, tolerances and formal acceptance thresholds. Record sample identification, calibration status, observation bandwidth and probe loading where relevant.

## Execute representative cases

1. Define the operating envelope and select combinations of supply, load, temperature, clock, traffic and power modes that test margins. Keep a known-good baseline across fixture changes.
2. Specify stimulus, observation point, trigger, expected result, pass threshold, measurement uncertainty and stop conditions. Establish a safe fixture state and output limits before powering a unit or injecting conditions.
3. Use repeatable measurement windows and distinguish fixture failure from product failure with a cross-check. Annotate resets, supply droop, drift and lost captures. Document environmental conditions and instrument bandwidth.
4. Confirm unexpected results before modifying production firmware or hardware. Retain raw captures and record the precise pre/post configuration for each run.

## Verify and deliver

For an SPI sensor at voltage and temperature corners, capture SCK and MISO at the receiver, verify setup/hold margin against actual limits and account for probe/loading error. Return a requirements-linked matrix, measured margins, device/build IDs, unresolved deviations and achieved L0–L5 levels. Assign L5 only for completed qualification against the applicable defined requirements.
