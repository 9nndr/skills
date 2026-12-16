---
name: iot-networking
description: "Design or repair MQTT and HTTP sessions, delivery semantics, telemetry queues and application reconnect behavior on embedded IP links."
---

# IoT Networking

## Establish delivery semantics

Get protocol and client versions, broker or service contract, credential and clock lifecycle, reconnect budget, persistence limits, and expected behavior across sleep, reset and long outages. Determine what counts as delivered and whether the receiver supports deduplication.

## Design the session

1. Model interface, IP readiness, transport, authentication and application readiness as separate states. Assign each a deadline, cancellation path and one retry owner so timers cannot multiply across layers.
2. Choose delivery handling per message class. Track in-flight entries against their session, distinguish transport acknowledgement from application acceptance, and use explicit idempotency keys where repeated requests have side effects. Inspect broker session expiry and client subscription restoration together.
3. Set message and byte limits for both transient and durable queues. Define expiry, backpressure and power-cut behavior. Include peak reconnect traffic, bounded jittered retry, sleep schedule and energy budget.
4. Verify trust anchors, hostname validation, clock readiness, and credential rotation with the deployed client. Gate retry by failure type. Preserve peer identity checks during diagnosis and redact bearer credentials and payloads.

## Verify and deliver

For MQTT reconnect after a long outage, distinguish a resumed broker session from a clean session and check resubscription, replay and deduplication. Exercise denial, DNS failure, interface changes, reboot and queue saturation with an authorized test service. Provide a state table, queue inequalities, reconnect traces and unresolved service assumptions. State achieved L0–L5 levels and realistic link conditions still untested.
