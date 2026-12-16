---
name: production-failure-analysis
description: "Analyze deployed firmware incidents and field returns using versioned crash evidence, cohorts, hardware provenance, containment and corrective-action verification."
---

# Production failure analysis

Use when a fleet, production lot or returned unit has failures requiring attribution and containment. Use embedded debugging for a lab-only defect with no field impact.

## Inputs

Gather authorized sanitized records, image IDs, board/BOM versions, build provenance, event counts and eligible denominators, deployment timing, environment, return history and recovery actions. Determine whether the device provides an intact first-failure record.

## Workflow

1. Preserve incident artifacts and timestamps. Read out retained state before reflash or destructive tests. Record chain of custody where relevant and limit exposure of device identifiers and customer data.
2. Normalize failure signatures by image and operating context. Compare affected and unaffected cohorts using denominators and exposure duration. Consider telemetry loss and survivorship bias.
3. Reconstruct the first failure and distinguish it from subsequent reset or recovery behavior. Form hypotheses that explain both observed anomalies and unaffected cases. Reproduce on a representative return or controlled fixture without modifying field assets.
4. Propose containment, corrective action and field-monitoring thresholds with ownership and rollback criteria. Evaluate regression and rollout evidence on exact release artifacts before any authorized rollout.

## Evidence and output

Return an incident timeline, impact estimate, cause and confidence, counterevidence, mitigation and corrective-action verification. Report L0–L5 and outstanding qualification or fleet observation. Treat correlation with an image rollout as a lead that still needs causal evidence.
