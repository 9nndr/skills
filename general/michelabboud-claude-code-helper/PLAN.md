# PLAN — claude-code-helper

*The plan that is running right now, and the index of the plan documents under `docs/plans/`. Status vocabulary: `draft` · `approved <date>` · `running` · `done <date>` · `parked <date, why>`. A plan not listed here as approved has no go (global rule 18).*

## Running

Nothing. The next candidates are the top items of `BACKLOG.md` (the two red workflows, then the refresh-CI version hygiene); each needs Michel's go.

## Index of plans

| Plan | Description | Status | Written | Approved | Updated |
|---|---|---|---|---|---|
| **rust-expert v3.0** (no plan file; the review's §5 was the plan) | Rewrite on the 2026-09-12 currency review: delete the textbook half, fix the four factual errors, add a per-release "since 1.85" table the refresh skill can maintain, align the model default with global rule 19a, distil against the public Rust skills, install to `~/.claude`. | `done 2026-09-12` — shipped as 2.11.15 | 2026-09-12 | 2026-09-12 — Michel: "fix the skill in ~/.claude and also in its repo"; "create the ultimate rust skill for our need" | 2026-09-12 |
| `2026-07-10-skill-plugin-review-plan.md` (+ `…-raw-appendix.md`) | 120-finding read-only review of every skill, plugin and MCP server, curated into remediation phases 1–5 | `done 2026-07-10` — shipped as 2.11.7 → 2.11.14 (`CHANGELOG.md`) | 2026-07-10 | 2026-07-10 (ultracode authorization) | 2026-07-10 |
| `2026-07-09-fable-night-sweep-plan.md` | Fleet health sweep; update-check / manifest coherence | `done 2026-07-09` | 2026-07-09 | 2026-07-09 | 2026-07-09 |
| `agent-triggers-feature-proposal.md` | Declarative agent triggers and hooks | `draft` — no approval recorded; `trigger-matcher/` and the `triggers:` frontmatter field exist beside it | 2025-01-25 | — | 2025-01-25 |
