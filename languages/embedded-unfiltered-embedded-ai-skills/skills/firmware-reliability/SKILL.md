---
name: firmware-reliability
description: "Design fault containment, degradation, watchdog supervision and recovery for embedded firmware, or investigate changes to reset policy, progress checks and retry budgets."
---

# Firmware Reliability

## Define the recovery contract

Get failure modes, required service availability and safe outputs, fault latency budget, clock/reset domains, actual watchdog and low-power behavior, persistent reset evidence, and retry/endurance budget. Establish what each critical task must accomplish and within what time.

## Build progress-based supervision

1. Represent component health by bounded progress milestones with independent monotonic timing. Feed a watchdog only after critical progress contracts hold. Distinguish stalled work, acceptable wait, and intentionally inactive workloads.
2. Choose the least disruptive recovery compatible with a safe output state. Bound attempts and escalation time across interface recovery, subsystem restart and full reboot. Prevent reboot cycles by retaining limited evidence/counters with a defined retention and reset policy.
3. Capture original reset causes and critical context before initialization clears state. Design lock-free or bounded snapshot paths where failures can hold locks. Preallocate or bound logging and avoid unbounded flash hits on early resets.
4. Check hardware watchdog window, oscillator tolerance, debug freeze and sleep semantics against the actual target documentation. Use an independent hardware watchdog where the requirement needs coverage of software supervision failure.

## Verify and deliver

For intermittent watchdog resets, correlate per-task progress, minimum feed interval, reset flags and retained state. Exercise blocked bus, dead task, forbidden early kick, sleep/wake and induced reset loops on an authorized bench. Return a fault-to-action table, watchdog timing budget, reset evidence and measured recovery time with achieved L0–L5 levels. Faults outside the exercised coverage remain open.
