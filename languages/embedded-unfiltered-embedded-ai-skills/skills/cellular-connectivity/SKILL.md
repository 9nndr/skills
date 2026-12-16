---
name: cellular-connectivity
description: "Diagnose modem startup, SIM readiness, network registration, packet attachment and data context failures on owned cellular IoT devices. Use the platform SDK skill for application integration or SDK APIs."
---

# Cellular Connectivity

## Capture the identity and timeline

Collect module SKU, modem firmware, board and power-supply revision, radio access technology, SIM or eSIM provisioning class, operator configuration, antenna and data-path setup, and redacted command/URC timestamps. Use the exact AT command reference and operator requirements.

## Resolve the earliest failing stage

1. Establish power and reset timing, UART or USB readiness and stable command response. Compare voltage at the module pins with current demand during attach. A recovered AT channel can conceal a brownout.
2. Separate SIM availability, registration for the intended service domain, packet service, active packet data context, IP assignment and application reachability. Capture reject causes and service indications before repeated resets discard evidence.
3. Correlate band/RAT compatibility, antenna setup, network selection and provisioning with known-good components. Preserve APN and authentication settings until evidence implicates context establishment. Signal metrics and reject codes require the modem/RAT interpretation.
4. Correlate unsolicited notifications with transactions using a single parser and explicit state invalidation. Assign retry ownership and budget. Account for operator limits, metered traffic and data-sleep interactions.

## Verify and deliver

If registration succeeds but DNS never resolves, ground the next step in context and IP evidence. Compare known-good SIM or antenna on authorized hardware, then test recovery in representative coverage. Return the staged timeline, first failed stage, evidence, comparison conditions and safe retry policy. Report L0–L5 evidence and environmental coverage. Redact subscriber and equipment identifiers from shared traces.
