# Mobile release engineering guide

This repository is a standalone Agent Skill. `SKILL.md` is the entry point. Keep the release process in `references/` and sample data in `examples/`.

The Bash entry point delegates to a dependency-free Node.js validator. It compares the expected target with EAS's resolved configuration and emits only field names and outcomes. Keep store, device, and artifact evidence explicit. Automated checks operate on configuration and must not start builds, submit binaries, or publish.

Use synthetic example values. Check vendor requirements against primary sources before changing the runbook. Test changes with `node --test scripts/check-env.test.mjs` and the offline demo in the README. Keep the bundled copy in fstack aligned with the standalone skill.
