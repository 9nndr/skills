# design-skills

![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)
![Skills](https://img.shields.io/badge/skills-11-brightgreen.svg)

**Agent Skills for design engineers. Each one ends in something concrete: a contract, a report, a file, or a commit.**

[Install](#install) · [Skills](#skills) · [Workflows](#workflows) · [Compatibility](#compatibility) · [FAQ](#faq)

<!-- TODO: add demo GIF -->

I never accepted that designers don't build. These are skills I use myself, in whatever coding agent I'm on that day.

I'm Cosme Faé, a design engineer and agent architect ([hellofae.com](https://hellofae.com)). Most of my work now is agentic experience design: systems that decide, explain, and act on their own, and still need to feel trustworthy to the people depending on them. This repo holds the toolkit: Figma-to-code, git and doc discipline, and a few career, finance and news extras.

All content is in English. It's meant to be usable by anyone, not tied to any single workspace or language.

## Install

With the [`skills` CLI](https://github.com/vercel-labs/skills):

```bash
# Choose from all skills
npx skills add cosmefae/design-skills

# One skill
npx skills add cosmefae/design-skills --skill screen-contract

# List what is available
npx skills add cosmefae/design-skills --list
```

Claude Code can also install them as plugins:

```
/plugin marketplace add cosmefae/design-skills
/plugin install screen-contract@design-skills
```

Swap `screen-contract` for any skill name below.

## Skills

### Design

| Skill | What it ships | Example prompt |
|---|---|---|
| [`screen-contract`](design/screen-contract) | A structural JSON contract from a Figma frame, screenshot, or brief, confirmed by you before any code | *"Generate the screen contract for this frame"* |
| [`figma-shadcn-hygiene`](design/figma-shadcn-hygiene) | A cleaned-up Figma frame and a Hygiene Report: renames, shadcn/ui mapping, token gaps | *"Run figma-shadcn-hygiene on the selected frame"* |
| [`figma-shadcn-visual-match`](design/figma-shadcn-visual-match) | shadcn/ui code plus a Visual Match Report with Figma and local screenshots | *"Implement this frame and check the visual match"* |

### Dev workflow

| Skill | What it ships | Example prompt |
|---|---|---|
| [`commit-guided`](dev/commit-guided) | A Conventional Commits commit and a pull request | *"Commit and open a PR"* |
| [`write-handoff`](dev/write-handoff) | A `HANDOFF.md` with state, file references, verify commands, next steps | *"Write a handoff for this task"* |
| [`sync-references`](dev/sync-references) | An audit of broken links, orphan files and `llms.txt` drift, with updated indexes | *"Sync references in this repo"* |
| [`standardize-md-skills`](dev/standardize-md-skills) | An audit and standardization of `SKILL.md` and project Markdown | *"Audit the skills in /path/to/project"* |
| [`security-auditor`](dev/security-auditor) | A read-only findings report on a Claude Code environment, ordered by severity | *"Run a security audit"* |

### Extras

| Skill | What it ships | Example prompt |
|---|---|---|
| [`career-boost`](extras/career-boost) | A resume or LinkedIn diagnosis, rewrite, and job fit score | *"Optimize my CV for this job description"* |
| [`crisis-investing`](extras/crisis-investing) | Three scored strategies for a crisis scenario. Educational, not financial advice | *"Build strategies for a global recession scenario"* |
| [`ai-daily-brief`](extras/ai-daily-brief) | A themed brief of the day's AI news, deduplicated across sources | *"Give me today's AI brief"* |

## Workflows

1. **Figma to code with a visual gate.** [`figma-shadcn-hygiene`](design/figma-shadcn-hygiene) then [`figma-shadcn-visual-match`](design/figma-shadcn-visual-match). The Hygiene Report is the input of the second step.
2. **Contract before code.** [`screen-contract`](design/screen-contract), confirm the JSON, then ask your agent to implement it.
3. **Close a task cleanly.** [`sync-references`](dev/sync-references), then [`write-handoff`](dev/write-handoff), then [`commit-guided`](dev/commit-guided).

## Compatibility

| Agent | Project skills folder | Install |
|---|---|---|
| Claude Code | `.claude/skills/` | `npx skills add cosmefae/design-skills -a claude-code` |
| Cursor | `.agents/skills/` | `npx skills add cosmefae/design-skills -a cursor` |
| Codex | `.agents/skills/` | `npx skills add cosmefae/design-skills -a codex` |

Each skill is a `SKILL.md` folder following the [Agent Skills specification](https://agentskills.io). Requirements and limits:

- The Figma skills need a Figma MCP server. The visual match step also needs a way to screenshot your local app, such as Playwright MCP.
- `commit-guided` needs `git` and the GitHub CLI. The `sync-references` script needs `zsh`.
- `security-auditor` audits Claude Code configuration only.
- Some frontmatter, such as `allowed-tools`, may be ignored outside Claude Code.

## Why this over writing your own

| | From scratch | Generic prompt libraries | This repo |
|---|---|---|---|
| Battle-tested | No — new, untested | Rarely — written for demos | Yes — every skill shipped from a real workspace friction point |
| Figma-to-code pipeline | Build it yourself | Not included | Included, with a visual fidelity gate |
| Git/PR discipline | Ad hoc | Not included | Included (`commit-guided`) |
| Provenance transparency | N/A | Usually unclear | Every skill tags its origin in frontmatter |

## FAQ

**Do I need Claude?** No. The skills are Markdown instructions. See [Compatibility](#compatibility) for the exceptions.

**Why are there non-design skills?** They come from the same working toolkit. They live in `dev/` and `extras/`.

**I installed from `claude-skills`. What changed?** The repo was renamed and the folders moved. See [CHANGELOG.md](CHANGELOG.md).

## Structure

- `design/`, `dev/`, `extras/`: one folder per skill, each with `SKILL.md`
- `.claude-plugin/marketplace.json`: skill catalog, also used by the `skills` CLI to find category folders
- `llms.txt`: machine-readable index of this repo

## Provenance

Every `SKILL.md` in this repo carries a `Provenance:` line in its frontmatter. The value is always quoted, since it contains its own colon:
- `Provenance: "original: [cosmefae](https://hellofae.com)"`: built from scratch for this repo
- `Provenance: "adapted from a private workspace skill: [cosmefae](https://hellofae.com)"`: generalized from a personal workspace skill (the case for everything currently in the repo)
- `Provenance: "adapted from [@handle](url), used with permission: <restriction>"`: reserved for skills sourced from a named third-party author under explicit permission/restriction

## Contributing

Found a rough edge, or built a skill that fits the same bar (real friction, actually used, provenance tagged)? See [CONTRIBUTING.md](CONTRIBUTING.md).

## License

[MIT](LICENSE)

---

If this saved you the trouble of writing one of these yourself, a star helps others find it.

[![Star History Chart](https://api.star-history.com/svg?repos=cosmefae/design-skills&type=Date)](https://star-history.com/#cosmefae/design-skills&Date)
