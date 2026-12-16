---
name: firmware-release-management
description: "Assemble or audit an embedded firmware release, including artifact identity, size and compatibility gates, evidence traceability, signing, release notes, deployment readiness and rollback."
---

# Firmware Release Management

## Define the release candidate

Get source revision and clean/dirty status, approved version rules, target matrix, toolchain and dependency identities, build configuration, bootloader/data compatibility, acceptance gates and rollout approvals. Determine which artifact form each installer consumes.

## Trace the same candidate through verification

1. Record the produced ELF plus distributed binary/package hashes, size and partition footprint, memory margin evidence, and relevant metadata. Distinguish signed wrapper hashes from the contained image and retain provenance and comparable test artifacts.
2. Check change impact by supported board, bootloader, radio stack and data history. Tie each gate to actual build/test outputs, board fixtures and candidate identity. Treat undocumented substitutions and missing evidence as open release decisions.
3. Run approved signing and packaging interfaces only when authorized. Retain approvals and public verification data. Keep private keys and credentials outside the release bundle and logs.
4. Define field rollout signals, rollout stop criteria, data/schema rollback constraints, recovery instructions and owner. Preserve version and hardware constraints in release notes.

## Verify and deliver

When a candidate was rebuilt after testing, reconcile identity and decide which evidence must be rerun before approval. Return a release checklist with candidate hashes, compatibility matrix, actual gate status, known issues, and rollback evidence. Report achieved L0–L5 levels per relevant requirement. Distinguish candidate preparation from authority to publish or deploy.
