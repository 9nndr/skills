---
name: bluetooth-development
description: "Design or debug BLE advertising, connection establishment, GATT, pairing, bonding, and throughput for an embedded peripheral or central, including failures tied to MTU, controller resources, or reconnects."
---

# Bluetooth Development

## Establish the connection contract

Get controller and host stack revisions, peer OS/client, topology, security requirements, supported PHYs and timing, GATT schema, expected payload rate and energy envelope. Capture a controller trace or authorized over-the-air trace where available.

## Implement or diagnose

1. Separate discovery, connection, link security and service access. Check negotiated parameters in the actual connection event trace before estimating transfer time or changing defaults.
2. Specify characteristic properties, permissions, CCCD handling and version behavior. Plan service changes with peer caching in mind and define per-bond identity handling, erasure and reconnection behavior. Treat association method and link security level as explicit requirements.
3. Distinguish ATT MTU, controller data length, connection interval, packets per event and host/controller flow control. Bound queues and select notifications, indications or writes based on confirmation and backpressure semantics.
4. Keep protocol callbacks bounded and document buffer lifetime. Test concurrent links and Wi-Fi coexistence where applicable before attributing loss to the application.

## Verify and deliver

For a characteristic that stops notifying after reconnect, record the peer identity, CCCD state, negotiated settings and application queue depth. Exercise fresh pairing, bonded reconnect and stale peer cache with target OS versions. Return the GATT/permission contract and measured throughput and power conditions, with achieved L0–L5 levels. Protect pairing material and allow only authorized trace collection.
