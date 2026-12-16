---
name: quectel-development
description: "Integrate a specific Quectel modem or OpenCPU SDK using the matching AT dialect, task APIs, power and serial control, and module firmware."
---

# Quectel development

Use for Quectel module-specific interoperation or OpenCPU implementation. Use cellular connectivity for operator and modem registration strategy independent of command dialect.

## Establish target identity

Confirm Quectel family, exact module SKU and hardware and firmware revisions, carrier board and host MCU/revision, SDK and AT document versions, compiler/version, and application version. Mark the host MCU as inapplicable where appropriate. Verify features and timing in documents for that exact module and SKU.

## Workflow

1. Decide whether application logic runs on a host or OpenCPU. Verify module power rails and current peaks, ON/OFF and reset sequencing, UART levels and flow control and wake/sleep signals with board evidence.
2. Preserve command and unsolicited result code chronology with timestamps and sensitive fields redacted. Route interleaved lines by state, serialize incompatible commands and bound timeout, retry and reset behavior. Confirm responses and payload boundaries against the matching AT reference.
3. For OpenCPU, verify SDK callback and task context, message ownership, object lifetime, region access and resource constraints. Keep callbacks bounded and account for asynchronous events across modem reset.
4. Verify cold boot, repeated attach, brief supply or network interruption and recovery on authorized representative equipment. Preserve module identity and configuration critical to recovery.

For a sanitized serialized capture, run [at-log.py](scripts/at-log.py) with `/path/modem.log --json` to locate final results and open commands. Check the [capture format](references/at-capture.md) before attributing interleaved lines.

## Evidence and output

Provide the host or module contract, a sanitized timed trace and observed or planned bench checks with L0–L5. For example, distinguish modem restart from a stalled transmit using supply capture and boot events before changing UART timeouts.
