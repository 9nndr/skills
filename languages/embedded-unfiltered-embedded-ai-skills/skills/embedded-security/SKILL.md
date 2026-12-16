---
name: embedded-security
description: "Review and harden embedded firmware trust boundaries, credential lifecycle, secure boot configuration, defensive parsing and production debug access. Apply to authorized defensive design, review and remediation."
---

# Embedded Security

## Define the assets and operating state

Get product and hardware revision, threat model, trust roots, provisioning and update process, debug interfaces, and applicable requirements. Separate factory, development, field, service and decommissioned states. Work with redacted data and public fingerprints or test credentials.

## Review the trusted path

1. Trace every untrusted input from transport or persistent storage to validation and ownership. Review length arithmetic, bounds, parsing states, authentication before sensitive transitions, and least-privilege interfaces. Verify rejected inputs through safe existing fixtures and defensive unit tests.
2. Trace firmware authenticity from immutable or protected root to the handoff, including manifest binding, device compatibility, key rotation and recovery artifacts. Identify the authenticated fields and the state affected by a partially completed operation.
3. Document where device identities are generated, injected, retained, rotated and retired. Check logging and crash artifacts for credential exposure. Use maintained crypto implementations and the product's approved provisioning workflow.
4. Assess release and service debug policy, factory transitions and irreversible changes to hardware protection. Require an authorized recovery plan and representative sacrificial devices before any irreversible provisioning step.

## Verify and deliver

For a signed-update design review, validate that hardware identity and version policy are bound to authenticated metadata using approved test keys. Return a traceable set of findings with impact, assumptions, remedy, residual risk and achieved L0–L5 evidence for each material claim. State assurance gaps where implementation, test or hardware evidence is missing.
