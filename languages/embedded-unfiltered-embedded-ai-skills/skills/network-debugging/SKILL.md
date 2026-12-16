---
name: network-debugging
description: "Localize IP, DNS, TCP, UDP or TLS failures using aligned device logs, endpoint settings and authorized packet captures."
---

# Network Debugging

## Collect aligned evidence

Get the expected topology, interface and address assignment, naming, service endpoint and protocol, device network stack/library version, clock status, and logs/captures from permitted observation points. Note capture point, packet offload effects, dropped records and time uncertainty.

## Diagnose by protocol phase

1. Identify the first step with divergent evidence: link/address, neighbor resolution, route, DNS result, transport setup, TLS, or application response. Compare successful controls using the same endpoint, interface and credential policy.
2. For TCP compare SYN/SYN-ACK, resets, retransmits, window and timeout behavior across capture points. For UDP capture both directions where possible and distinguish an absent response from missed receive handling or fragmentation. Account for NAT, IPv4/IPv6, MTU and interface changes as evidence warrants.
3. For TLS record verified error codes, SNI/hostname, chain, trust store revision, validity dates and device time. Keep certificate, hostname and time validation enabled. Inspect library capabilities against service policy before proposing cipher or protocol changes.
4. Trace socket ownership, blocking mode, return values, partial reads/writes and cancellation. Bound timing and de-duplicate retries. Do not make live service changes without authorization.

## Verify and deliver

For a certificate error after boot, compare device time readiness and chain verification at the moment of the handshake. Demonstrate successful recovery and rejection with an invalid chain in an authorized lab. Return a packet/log timeline, failing phase, evidence and narrowed next test. Report L0–L5 levels and blind spots from capture scope or encryption.
