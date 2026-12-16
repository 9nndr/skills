# Install using the Skills CLI

Install a supported Node.js LTS version with npm (CI uses Node 22+ and pins the CLI in SKILLS_CLI_VERSION). No separate npm package for this skill is required. The public GitHub repository is the source of truth.

From the project directory:

```sh
npx skills add vzubcu/dotnet-48-master-architect-skill --list
npx skills add vzubcu/dotnet-48-master-architect-skill --skill dotnet-48-master-architect
```

Select agents interactively or specify one with -a. Add -g for user-wide installation and --copy if symlinks are undesirable. Example:

```sh
npx skills add vzubcu/dotnet-48-master-architect-skill --skill dotnet-48-master-architect -g -a codex
```

Agent selector (consult the [upstream agent table](https://github.com/vercel-labs/skills/blob/main/docs/agents.md) for current paths):

| Client | Selector |
|---|---|
| Codex | codex |
| Claude Code | claude-code |
| Cursor | cursor |
| GitHub Copilot | github-copilot |
| Gemini CLI | gemini-cli |
| JetBrains Junie | junie |
| Cline | cline |

Restart or reload your agent if needed; installation is not proof that a particular version activates the skill. Ask it to use dotnet-48-master-architect when maintaining a Framework project. The scanner is optional (Python 3.9+); Windows target packs and MSBuild remain separate requirements.

## Maintenance

```sh
npx skills list
npx skills list -g
npx skills check
npx skills update dotnet-48-master-architect
npx skills remove dotnet-48-master-architect
```

Run project commands from the original project directory. Use -g for global update/removal. A check can exit 1 when updates or local changes exist. Review changes before updating; keep your customized copies separately. For reproducibility, use a versioned GitHub release or explicit Git ref supported by your CLI.

If discovery fails, use the canonical direct URL:

```sh
npx skills add https://github.com/vzubcu/dotnet-48-master-architect-skill/tree/main/.agents/skills/dotnet-48-master-architect
```

The existing six mirror folders remain identical; the explicit --skill selection avoids ambiguity. Do not copy only SKILL.md: references/ and scripts/ are required for the complete experience. For offline installation see distribution.md.

## Catalog and privacy

The [skills.sh FAQ](https://skills.sh/docs/faq) explains that ranking/indexing follows genuine installation telemetry. No separate npm publish or catalog submission is required. Catalog appearance is not guaranteed immediately; no artificial installs or telemetry are generated in CI. The upstream CLI supports DISABLE_TELEMETRY=1 or DO_NOT_TRACK=1 to opt out; this also disables CLI security-audit requests, so review the source and use normal audit settings for interactive installs.

## Verification

CI runs the official Agent Skills reference validator at a pinned revision, plus the pinned Skills CLI against the actual checkout in isolated temporary directories on Linux and Windows. It checks discovery, all 17 installed files byte-for-byte, selected agent destinations, global/project installation and scanner execution. A disposable local Git source verifies an actual changed-reference update without publishing synthetic installs. Public-source smoke checks exercise GitHub shorthand and check/update commands; an unchanged upstream is a no-op update, not evidence of migration between two real release versions. AI client runtime activation is separately evaluated.
