# Development guide

Read the repository-level [AGENTS.md](../AGENTS.md) when editing the library.

## Initial implementation plan

1. Inventory the workspace and local skill and plugin paths. Confirm discovery, metadata and instruction precedence with OpenAI, and review the Superpowers workflows and license upstream.
2. Define scope and activation boundaries in the [catalog](skill-catalog.md). Write core and platform guides alongside the independent specialist groups.
3. Package calculators with their owning skill. Validate structure before deploying a profile into disposable user directories.
4. Test conflict detection, repeat installation, safe removal and utility arithmetic. Review definition coverage and record model and hardware verification separately.

## Editing a skill

Start with a concrete request the skill should handle and one it should defer. Add `skills/<name>/SKILL.md` with YAML `name` and `description`, and include the name in the manifest and relevant profiles. Use relative links to package-local references and scripts. Add references for detailed work that benefits from separate loading. Include a worked synthetic example and identify the evidence needed to accept its result. Document new dependencies and update evaluation coverage when routing changes.

Run the commands under verification in the [README](../README.md). Use the installed skill-creator validator as an additional compatibility check when available. Review instruction changes for behavior and scope beyond schema validity.

Keep installer behavior in `scripts/deploy.py` and platform-specific filesystem calls in `scripts/platform_fs.py`. Check the public Python CLI and native wrappers with disposable homes. Record new host requirements and test evidence in the [compatibility matrix](compatibility.md) and [verification framework](verification-framework.md).
