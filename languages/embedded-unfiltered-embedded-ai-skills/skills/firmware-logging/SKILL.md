---
name: firmware-logging
description: "Design embedded firmware diagnostics and trace pipelines with severity, event schemas, rate limits, timing provenance, crash evidence, or bounded storage and transport."
---

# Firmware Logging

## Establish observability constraints

Get logging consumers, throughput and latency budgets, ISR/task contexts, clock domains, retention, crash path, reset behavior and redaction policy. Identify events whose absence would make a failure indistinguishable from telemetry loss.

## Design the record and path

1. Use stable event IDs, schema version, boot/image identity, severity and explicit time units. Preserve monotonic order through wrap or reset and include wall-clock correlation quality where required.
2. Size the queue in encoded bytes at burst rate and specify overflow policy, dropped-record counters and priority handling. Choose format cost and write frequency using measured ISR/task overhead, transport latency, flash wear and power budget.
3. Keep ISR and fatal paths bounded, clarify reentrancy, and avoid blocking on software that may already be stalled. Use delayed rendering where string formatting dominates cost. Protect retention integrity and record reset reason before it can be cleared.
4. Remove credentials, identifiers and sensitive payloads from logs. Validate redaction at every output sink. Separate timestamp interpretation from actual event occurrence when transport buffers can stall.

For a normalized uptime log, run [firmware-log.py](scripts/firmware-log.py) with `/path/device.log --json` before opening the raw capture. Read the [log format](references/log-format.md) when timestamp or record framing is ambiguous.

## Verify and deliver

When a serial log stops just before a crash, verify whether events were generated and dropped, blocked, or lost on reset. Measure timing impact, overflow accounting and crash snapshot recovery with production settings. Return the event schema, logging/retention policy, resource cost and achieved L0–L5 evidence. Label inferred history where instrumentation gaps remain.
