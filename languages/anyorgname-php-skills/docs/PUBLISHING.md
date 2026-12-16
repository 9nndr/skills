# Publishing (v0.1.0)

Publish gate (§30 P4 step 7): factory e2e stable **and** ≥ 50 stable skills pass
CI. Both are met — the catalog has 88+ stable skills and `factory eval` is green.

> Publishing is a maintainer action performed from a clean `main`. This document
> is the plan; no CI job publishes automatically.

## npm packages (§31.11)

| Package | Contents | License |
|---------|----------|---------|
| `@php-skills/skills` | Core `skills/`, `graph/`, `recipes/`, `compat/` (no atoms required) | MIT |
| `@php-skills/cli` | CLI + all subcommands | MIT |
| `@php-skills/plugin-sdk` | Plugin author SDK | MIT |
| `@php-skills/plugin-phpstan` | First-party plugin (optional install) | MIT |

Toolchain packages (`core`, `compiler`, `graph`, `validator`, `scorer`, `eval`,
`recipes`, `contracts`, `resolver`, `executor`, `telemetry`, `codegen`, `factory`)
are `private` workspace internals consumed by `@php-skills/cli`.

## Release steps

```bash
npm run build                 # full pipeline must be green (golden 10/10)
git diff --exit-code          # no generated drift
npm version 0.1.0             # tag
# maintainer publishes the four public packages:
#   npm publish --access public   (per package, from a publishable build)
```

## Consumer install

```bash
npx -y skills add anyorgname/php-skills --skill='*' --agent cursor --yes
npx -y skills add anyorgname/php-skills --recipe='laravel-api' --agent cursor --yes
```

## What ships

Published `@php-skills/skills` includes **compiled** `skills/` (derived),
`graph/*.json`, `recipes/*/RECIPE.md`, and `compat/*.json`. Atoms
(`knowledge/atoms/`) stay in the git repo for contribution; they are not required
at install time.
