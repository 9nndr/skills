---
name: system-design-review
description: "Challenge embedded system designs, tradeoffs and decision assumptions across hardware, firmware, power, timing, storage and interconnect with evidence and counterexamples."
---

# System Design Review

## Assemble the review baseline

Get the proposed design and alternatives, system requirements, interfaces, hardware and firmware versions, budgets, evidence and ownership. Begin with the decision under review and how costly reversal would be.

## Test claims at their boundaries

1. Separate observed facts, calculations, estimates and assumptions. Check provenance and compare against the likeliest contradictory evidence. Identify conclusions that depend on correlated assumptions or missing worst-case information.
2. Follow representative flows across startup, normal operation, overload, sleep, update, power loss and recovery. Inspect budgets for concurrency and shared resources, and determine who owns detection, timeout and recovery at each interface.
3. Compare viable alternatives against the same requirements. Identify which measurement or prototype would change the choice, then weigh the cost and deadline of obtaining that evidence.
4. Present issues by severity with requirement impact, evidence, condition of occurrence, owner and smallest credible fix or evidence request. Keep safety or irreversible manufacturing choices linked to explicit acceptance and recovery.

## Verify and deliver

If low-power mode is claimed safe during acquisition, compare wake timing, retained peripheral state, buffering, and actual traffic arrival conditions. Return scoped findings, open assumptions, decisions and achieved L0–L5 evidence per decisive claim. For a full risk register or mitigation tracking use an engineering risk analysis workflow.
