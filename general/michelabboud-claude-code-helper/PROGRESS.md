# PROGRESS — claude-code-helper

*Current state of the repository. Newest first. What shipped is in `CHANGELOG.md`; what is planned is in `PLAN.md`; what is deferred is in `BACKLOG.md`.*

## Where we are (2026-09-12)

- Repo version **2.11.16**; `VERSION`, `package.json` and `component-versions.json#repoVersion` agree. Last shipped work: route-language-task 1.0.2, the dev-dispatch ceiling (2026-09-12).
- Inventory: 60 agents (43 domain experts, 14 MCP-integrated, 3 core), 14 skills, 11 MCP servers on npm workspaces, `trigger-matcher`, `config-bundle`, `dashboard`.
- CI: `.github/workflows/ci.yml` runs the build/test/lint/validate matrix on every push and PR to `main` and **was red on the two pushes before this one**; the weekly `refresh-agents.yml` job has **failed on its last three scheduled runs** (2026-08-24, 08-31, 09-07). Both in `BACKLOG.md`; local checks are the evidence until they are fixed.
- Running now: nothing. Next is the backlog's top item.

## Log

- **2026-09-12** — **2.11.16.** route-language-task 1.0.1 → 1.0.2: the dev-dispatch ceiling (ADR 0004) — the bands end at `opus`; the Fable-class model plans, splits and reviews, never runs a lane. Installed to `~/.claude`.
- **2026-09-12** — **2.11.15.** Rule-12 baseline added. rust-expert 2.0.1 → 3.0.0: the currency rewrite (`Fabulous/docs/reviews/2026-09-12-rust-expert-agent-currency-review.md`) distilled against thirteen public Rust skills (`docs/reports/2026-09-12-rust-skill-survey.md`); default model `opus` (ADR 0003); route-language-task 1.0.1; `validate-repo.sh` false failure fixed. Handoff: `docs/handoffs/2026-09-12-fable-rust-expert-v3-rewrite.md`.
- **2026-08-17** — ADR 0002: route Codex work by risk, complexity and independent review (`docs/adr/`).
- **2026-07-10** — 2.11.7 → 2.11.14: skill/plugin/MCP remediation in five phases (NO-FAKES fixes across all 10 MCP servers, 1,217 tests green), dependency-audit close-out, repo-wide documentation consistency sweep. ADR 0001.
- **2026-06-23** — `lastRefreshed` timestamps added to all 60 agents in one commit (`075370f`); every agent's patch version was bumped with no content change (rust-expert 2.0.0 → 2.0.1). Logged in `BACKLOG.md` as a versioning-hygiene defect.
- **2026-05-08** — 2.11.0: `LSP` tool and complexity-aware model routing (patterns A+B+C) across the 16 language agents; the `route-language-task` skill was born.
- Earlier history: `CHANGELOG.md` and `docs/releases/`.
