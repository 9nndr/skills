# Architecture decisions
- ADR-001: exact target preservation over automatic upgrades. Accepted. Modernization is opt-in; lower maintenance risk.
- ADR-002: read-only static inventory, not an MSBuild replacement. Accepted. Python standard library, no project code execution; unknowns require actual toolchain evidence.
- ADR-003: progressive specialist loading, portable self-contained bundles. Accepted. Canonical .agents directory; generated mirrors preserve existing paths.
- ADR-004: tests distinguish static, compiled/runtime, and AI behavior. Accepted. No unsupported claims of cross-agent reliability.
- ADR-005: releases built deterministically, installation explicit. Accepted. No automatic overwrite or production changes.
