# Contributing

Thank you for contributing to php-skills. Everything here is **MIT** licensed.

## Setup

```bash
npm install
node packages/cli/bin/php-skills.mjs build   # full pipeline
```

## Golden rule: edit atoms, not compiled skills

`skills/**/SKILL.md` and `skills/**/references/*.md` are **generated**. Never edit
them by hand — the compiler will overwrite your change and CI (E013) will fail.
Edit `knowledge/atoms/**` and recompile.

## Adding a skill

1. `node packages/cli/bin/php-skills.mjs init <pack>/<name>` — scaffolds the
   manifest, a starter atom, a graph fragment, and an eval scenario file.
2. Author atoms per [AUTHORING.md](AUTHORING.md). Aim for the quality contract there.
3. Add graph edges in `graph/fragments/<pack>/<name>.yaml` (closed-graph rule).
4. Add ≥3 eval scenarios (≥1 negative; T2+ needs ≥2 decision scenarios).
5. Self-verify:
   ```bash
   php-skills compile --skill=<pack>/<name>
   php-skills score   --skill=<pack>/<name>
   php-skills eval    --skill=<pack>/<name>
   php-skills validate --skill=<pack>/<name>
   ```

## Quality gates

- Stable skills need Skill Quality ≥ 85 (Golden ≥ 95) with no dimension below 50%.
- Do not create skills without eval scenarios.
- Do not copy upstream documentation verbatim — synthesize.

## Constitutional changes (RFC → ADR)

Changes to schemas, the compiler, the eval harness, or the quality rubric are
**constitutional** (see `adr/governance.yaml`). Open an RFC (`rfc/template.md`),
get it Accepted as an ADR, then implement referencing the ADR (E026).

## Commit / PR

- Small, focused PRs. Reference affected skills.
- CI must be green: `atoms validate`, `graph validate`, `compile`, `validate`, `eval`.
