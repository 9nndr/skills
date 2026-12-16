---
name: embedded-multimedia
description: "Design or troubleshoot embedded audio or video capture, buffering, encoding, playback and packetized streaming when DMA, timestamps, clock drift, packet loss or latency matter."
---

# Embedded Multimedia

## Define units and clocks

Get sample or frame format, rates, timestamp source and time base, pipeline stages, DMA or device API constraints, codec and transport configuration, loss and latency limits, and memory/CPU budgets. Identify clock domains and wrap, reset, and discontinuity behavior.

## Budget each stage

1. Sketch producer, queue, consumer and buffer return ownership. Record whether queue units are bytes, samples, frames or packets. Estimate uncompressed throughput from actual layout and padding. Check DMA boundaries, cache ownership, and zero-copy lifetime at each handoff.
2. Separate packet reordering, burst loss, scheduling delay and source/sink drift using sequence numbers, presentation timestamps, queue occupancy and underrun counters. Preserve packet-capture timestamp limitations and ring-buffer overflow counters.
3. Allocate latency among capture, encode, packetization, transport jitter, decode and playout. Select explicit backpressure, drop policy and recovery. Consider jitter buffer depth against end-to-end latency and clock adaptation against sustained rate mismatch.
4. Use diagnostic signals and synchronized loopback where possible. Keep audio output and actuator levels within safe limits. Use supported codec/container behavior and confirm applicable license terms before redistribution.

## Verify and deliver

For audio underruns with intact received sequence numbers, compare jitter buffer occupancy and actual sink rate before classifying packet loss. Verify with isolated clock drift, jitter, loss, wrap, and long-run load. Report latency distribution, peak queue depth, dropped units and A/V drift with measurement provenance, achieved L0–L5 levels and setup limitations.
