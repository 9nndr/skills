---
name: communication-protocols
description: "Design or diagnose UART, SPI, I2C, CAN and RS485 links when framing, arbitration, electrical timing or DMA ownership determine correctness."
---

# Communication Protocols

## Establish the link contract

Get endpoint revisions, electrical levels and termination, role and clock configuration, transaction or wire format, traffic envelope, DMA mode, cache configuration, and any captures with probe locations. Use the actual reference manual and peer specification for timing and register semantics.

## Isolate the failing layer

1. Check electrical idle state, edge quality, timing and device selection at both endpoints. Correlate a raw capture with the analyzer decoder before treating a decoded error as proof.
2. Check the protocol-specific boundary. For UART, reconcile bit time, frame configuration and overrun flags. For SPI, inspect mode, CS hold, address and dummy cycles. For I2C, inspect address representation, ACK phase, rise time and clock stretching. For CAN, correlate bit timing, sample point and controller error state. For RS485, inspect direction turnaround against shift-register completion and bus idle.
3. Model the RX and TX buffer owner through callbacks, ISR publication and consumer access. Derive DMA producer position from the actual controller semantics, including wrap and overrun. Check descriptor alignment, memory reachability and cache-line ownership before proposing clean or invalidate operations.
4. Set bounded parsing, frame-length checks, resynchronization and overflow behavior. Treat idle gaps and DMA callbacks as transport events unless the protocol explicitly defines them as frame boundaries.

## Verify and deliver

For a UART circular DMA failure at rollover, compare captured octets with ring indices and consumer-visible bytes across contiguous and split frames. Exercise wraps, back-to-back traffic and overload. Return annotated timing, an ownership diagram or patch, worst-case throughput assumptions and recovery behavior. Preserve bus access and loaded electrical limits during bench work. Report achieved L0–L5 levels with artifact IDs and any untested physical timing.
