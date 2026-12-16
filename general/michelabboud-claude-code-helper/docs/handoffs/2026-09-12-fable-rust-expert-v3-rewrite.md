# Handoff — rust-expert v3.0 rewrite (claude-code-helper 2.11.15)

**Date:** 2026-09-12 · **By:** Claude (Fable, `fable@fabulous`) · **For:** Michel, or the next session in this repo.

## Where the repo is

- `main` at **2.11.15**, tagged `checkpoint/2.11.15`, pushed. `VERSION`, `package.json` and `component-versions.json#repoVersion` agree.
- Three commits this task, in order: the rule-12 baseline (`adae160`), the `validate-repo.sh` fix (`649f8f8`), and the task commit (rust-expert 3.0.0, route-language-task 1.0.1, ADR 0003, the survey, the changelog, this handoff).
- Installed to the live config: `~/.claude/agents/rust-expert.md` and `~/.claude/skills/route-language-task/SKILL.md` are byte-identical to the repo files, and `~/.claude` (a tracked repo) carries its own commit for that.

## What was done

1. **Rule-12 baseline** — `PROGRESS.md`, `ARCHITECTURE.md`, `PLAN.md`, `HANDOFF.md`, `BACKLOG.md`, `.env.example`, `docs/handoffs/`.
2. **rust-expert 2.0.1 → 3.0.0** — rewritten from the currency review (`Fabulous/docs/reviews/2026-09-12-rust-expert-agent-currency-review.md`), then distilled against thirteen public Rust skills (`docs/reports/2026-09-12-rust-skill-survey.md`). The agent's own changelog lists every removal, fix and addition.
3. **route-language-task 1.0.0 → 1.0.1** — per-language floors; Rust floors at `opus`.
4. **ADR 0003** — rust-expert dispatches on `opus` by default (`docs/adr/`, the four-digit directory).
5. **`validate-repo.sh`** — removed the check for the `commands/` directory that no longer exists.

## Verification (local, 2026-09-12)

- `npm run validate` — Files checked: 82 · Errors: 0 · Warnings: 0.
- `npm run test:scripts` — node suites: tests 35, pass 35, fail 0; bash suites: 19 passed, 0 failed and 6 passed, 0 failed.
- `npm run lint` — exit 0.
- `bash validate-repo.sh` — Passed 33 · Warnings 1 (pre-existing) · Failed 0 (was 1).
- The new agent's frontmatter parses; the three trigger regexes compile; all ten reference URLs returned HTTP 200.
- Every version claim in the agent was measured on this box: `rustc 1.98.0`, the toolchain's `releases.html` (1.86–1.98 dates verified), `cargo info` for 19 crates, docs.rs for axum 0.8.9, sqlx 0.9.0 source in the local registry.
- **Remote CI is not evidence here:** `ci.yml` was already red on the two previous pushes (run `32061293481` on 08-17, `29217356077` on 07-13, both failing in 12–15 s) — see `BACKLOG.md`. Check the run for `checkpoint/2.11.15` and, if it fails the same way, it is the pre-existing failure, not this change.

## Open, in order (all in `BACKLOG.md`)

1. Weekly `refresh-agents.yml` red on its last three runs; `ci.yml` red on the last two pushes. Diagnose from the full logs before touching anything.
2. Refresh-CI version hygiene: the CI script will prepend a `## Latest Updates` line to rust-expert and bump 3.0.0 → 3.0.1 on its next successful run, against the agent's own *Maintenance* contract. Fix the script (stamp only on real change, never bump from CI) before re-enabling the schedule.
3. Other language agents vs the rule-19a floors (`security-expert` first) — Michel's call.
4. `agents/domain-experts/README.md` stale counts; `JOBS.md` stale job; `docs/TODO.md` vs `PLAN.md` overlap — Michel's call.

## Gotchas

- Two ADR directories: `docs/decisions/` (001–005, three digits) and `docs/adr/` (0001–0003, four digits). New ones go to `docs/adr/`.
- The husky pre-commit hook runs lint-staged on staged TypeScript only; a docs-only commit prints "could not find any staged files matching configured tasks" — that is normal.
- `component-versions.json` must be regenerated (`npm run generate:versions`) in the same commit as any component version bump; the consistency test checks `package.json` against it.
- `~/.claude/.gitignore` is an allowlist; `agents/` and `skills/` are admitted, so the install shows up as a diff there and needs its own commit.

## Addendum — 2.11.16, same day

Michel asked whether a score of 10 should select the Fable-class model. His answer, and the standing order: Fable plans and reviews, it never runs a dev lane. `route-language-task` 1.0.2 now says so — the dev bands end at `opus`, a new *Above the Ceiling* section covers score 9–10 and the `opus` `ESCALATE:` path, and ADR 0004 records the decision and the rejected alternatives. `rust-expert` was not touched: its 3.0.0 text already says there is no higher tier to bounce to. Installed to `~/.claude` byte-identically, with its own commit there. Verification as above (local); the two red workflows are unchanged.
