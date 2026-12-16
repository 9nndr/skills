# ARCHITECTURE — claude-code-helper

*How the repository is put together and why. The file map is in `CLAUDE.md`; the decisions are in `docs/adr/` (four-digit numbers, current) and `docs/decisions/` (001–005, the 2026-02 originals).*

## 1. What this repository is

A **distribution source**. Components live here and users copy them into `~/.claude/` — agents to `~/.claude/agents/`, skills to `~/.claude/skills/`, hooks, statuslines and MCP servers to their own folders. The repo is also the teaching material about those components, which is why duplicates of Claude Code's built-in agents are kept on purpose (`CLAUDE.md`, "Agent Preservation Policy"). Nothing here runs in place except the MCP servers and the dashboard.

## 2. Component types and their contracts

| Type | Where | Contract |
|---|---|---|
| Domain-expert agent | `agents/domain-experts/*.md` | YAML frontmatter: `name`, `description`, `tools`, `model` (`sonnet` / `opus` / `haiku` / `opusplan`), `version`, `author`, `license`, `repository`, `issues`, `references` (official URLs typed `docs` / `release-notes` / `changelog` / `api-ref`); optional `triggers`, `visual`, `lastRefreshed`, `webSearchEnabled`. The body carries a `## Hello Protocol` and a `## Changelog`. Validated by `scripts/validate-frontmatter.mjs` (`npm run validate`). |
| MCP-integrated agent | `agents/mcp-integrated/*.json` | Same fields in JSON; references tool names exposed by the MCP servers. |
| Core agent | `agents/*.md` (3) | Same frontmatter; indexed like the others. |
| Skill | `skills/<name>/SKILL.md` | Lowercase `name` equal to the directory, `description`, version metadata, Hello Protocol. |
| Hook / plugin / integration | `hooks/`, `plugins/`, `integrations/` | Version metadata in frontmatter. |
| MCP server | `mcp-servers/<name>/` | TypeScript npm workspace depending on `mcp-shared` (`runServer()`, logger, path/URL sanitizers, response helpers); builds to `build/index.js`. |

## 3. Versioning

Two levels (ADR 002 in `docs/decisions/`):

- **The repository**: `VERSION` = `package.json#version` = `component-versions.json#repoVersion`, enforced by `scripts/__tests__/version-metadata-consistency.test.mjs`.
- **Each component**: its frontmatter `version` plus its own `## Changelog`. `scripts/generate-version-index.mjs` rebuilds `component-versions.json`; CI fails if the index drifts from the sources.

Tags follow the global namespace rule: `checkpoint/<VERSION>` per task, `v<VERSION>` for a release (`scripts/sync-version.sh --create-release` builds the GitHub release from `CHANGELOG.md`). The historical `v2.x.y` tags predate that rule and stay as they are.

## 4. The routing design (patterns A + B + C)

Every language agent carries three things: **(A)** a one-line model rubric in its `description` so a dispatcher can read the recommendation without opening the file; **(B)** the full per-language rubric in `skills/route-language-task`, consulted before dispatch; **(C)** a Complexity Self-Assessment Protocol in the agent body — it scores the task 1–10 and halts with an escalation message when the score exceeds the band it was invoked on. The universal bands are haiku 1–3, sonnet 4–6, opus 7–10. **Rust is the one agent with a floor of `opus`** (ADR 0003, 2026-09-12): unsafe/FFI, lifetimes, async internals and soundness live in the hard band, so a cheap first attempt costs more than it saves.

## 5. Knowledge refresh

The `references` URLs feed two consumers:

- the interactive `/refresh` skill (`skills/refresh`), which reads the fetched pages and edits the agent's knowledge sections by hand;
- the weekly CI job `.github/workflows/refresh-agents.yml` → `scripts/refresh-agents-ci.mjs`, which fetches the first **three** references per agent, scrapes version-looking strings, and — when it finds any — prepends a dated line to `## Latest Updates`, bumps the agent's patch version, stamps `lastRefreshed`, regenerates the index and opens a PR on `auto/refresh-agents`. `scripts/validate-references.mjs` link-checks every URL in the same workflow (non-blocking).

Known weakness: a scraped number is not a content change, so timestamps and patch versions can move while the knowledge does not (`BACKLOG.md`). Read `lastRefreshed` as "last touched", not "current".

## 6. Build, test, CI

npm workspaces monorepo (ADR 004): `mcp-shared` plus ten servers plus `trigger-matcher`. `npm run build:mcp` builds `mcp-shared` first, then every server; `npm run test:all` runs the workspace suites; `npm run test:scripts` covers the versioning scripts; `npm run lint` is zero-warning ESLint (husky + lint-staged run it on staged TypeScript at commit time); `npm run validate` checks frontmatter.

CI (ADR 005): thirteen jobs on push and PR to `main` — build and test matrices, type-check, lint, frontmatter validation, version-index sync, secrets scan, `npm audit`, ShellCheck, link validation, a startup benchmark. **No workflow publishes anything**: tags trigger nothing, and a push to `main` only runs checks.

## 7. Gotchas

- `agents/domain-experts/README.md` still describes the 2026-02 "P3" split (17 + 18 files); the directory holds 43 agents. The counts there are stale (`BACKLOG.md`).
- `docs/TODO.md` is the 2025–26 feature roadmap (1,225 lines). It is not the backlog; deferred items go to `BACKLOG.md`.
- `validate-repo.sh` is a standalone smoke check of the tree, not wired into CI.
- Two ADR directories exist by history. New ADRs go to `docs/adr/` with four-digit numbers.
- `JOBS.md` is an older AI-resumable work tracker; `PLAN.md` and `HANDOFF.md` are the live ones.
