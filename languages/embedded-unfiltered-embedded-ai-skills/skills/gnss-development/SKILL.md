---
name: gnss-development
description: "Integrate GNSS receivers and investigate acquisition, fix quality, time-to-first-fix, receiver messages, antenna conditions and time synchronization."
---

# GNSS development

Use when GNSS behavior or receiver firmware defines the problem. Use a serial protocol workflow for framing errors between devices when acquisition and receiver state are known.

## Establish target identity

Confirm receiver/module and firmware version, SoC/host MCU and board revisions, antenna and bias variants, SDK/protocol revision, compiler/version and application version. Mark unused MCU or compiler elements as inapplicable with context. Base receiver-specific choices on matching documentation.

## Workflow

1. Establish whether the test is cold, warm or hot and what time, position and assistance data is retained. Record antenna status, supply and bias, RF environment, sky visibility, constellation config and receiver power mode.
2. Validate transport, checksum, baud and configuration responses. Inspect signal and satellite counts, per-system signal quality and validity flags. Differentiate no data, no acquisition, no valid fix and stale fixes. Evaluate interference, antenna placement and host RF activity in controlled conditions.
3. Trace time from receiver validity through message epoch and PPS alignment. Record fixed offsets and jitter, antenna/receiver delays and clock reference. For host parses, verify malformed input and time rollover behavior.
4. Compare repeated controlled runs with a known-good receiver. State test start condition and timeout criteria. Protect sensitive location and time records when sharing outputs.

For a line-oriented NMEA capture, run [nmea-log.py](scripts/nmea-log.py) with `/path/receiver.nmea --json`. Use [input and status details](references/nmea-format.md) when the receiver emits proprietary or mixed messages.

## Evidence and output

Deliver sanitized traces, setup and acquisition or timing metrics, corrective action and achieved L0–L5. For example, test under a clear-sky reference and compare per-satellite signal quality after swapping the antenna path under otherwise matched conditions.
