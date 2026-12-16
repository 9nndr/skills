---
name: requirements-engineering
description: "Elicit, refine and trace measurable embedded product and firmware requirements, with defined conditions, tolerances, priorities, and acceptance evidence before implementation or qualification."
---

# Requirements Engineering

## Establish the decision space

Get stakeholder goals, proposed use conditions, hardware/software limits, parent requirements, known constraints, evidence retention and approval ownership. Resolve what is mandated versus still a design choice.

## Write observable requirements

1. Give each requirement a stable ID, one required outcome, operating state, stimulus and measurable threshold with units/tolerance. Include start/stop conditions and environment for timing, energy and reliability metrics.
2. Derive interface and resource requirements from system claims. Record trade-offs and conflicts such as startup time versus energy, packet rate versus radio duty cycle, or fail-safe deadline versus write completion. Link assumptions to owners.
3. Identify degraded and reset behavior when relevant. Allocate each requirement to component owners and an acceptance method that actually observes it. Preserve change history and distinguish requested thresholds from measured baselines.
4. Close gaps by asking only decision-bearing questions or keeping an explicit unresolved field. Use authorized and repeatable test conditions. Escalate ambiguous safety-relevant acceptance criteria before qualification claims.

## Verify and deliver

Replace a requirement like “quick reconnect” with testable timing from named link and application states under a stated coverage condition, leaving stakeholder-owned thresholds open if unknown. Return a traceability matrix, acceptance methods and conflicts. Report achieved L0–L5 levels and what evidence is needed to close each open claim.
