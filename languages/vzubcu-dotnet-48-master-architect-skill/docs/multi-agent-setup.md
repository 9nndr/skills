# Installation and specialist routing

Copy the entire skill directory, including references/ and scripts/. The .agents bundle is canonical; the other five bundles are byte-identical mirrors. Client discovery differs by version; consult current client documentation. Use scripts/install.ps1 on Windows with an explicit destination skills directory. It supports -WhatIf and backup-preserving -Force.

The six original specialist files under agents/ and eight additional enterprise references plus runtime operations ship inside the bundle. The orchestrator loads only relevant references; delegates only if the host supports it, otherwise uses single-agent fallback. The read-only Python inventory is optional and bundled.

Run python scripts/sync_bundles.py after edits, then python scripts/validate_skill.py and the test suite. See distribution.md for packaging. No claim that every client automatically discovers every mirror.

Preferred online installation: `npx skills add vzubcu/dotnet-48-master-architect-skill --skill dotnet-48-master-architect`. See [CLI guide](skills-cli.md) for agent selection and updates.
