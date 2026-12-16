# 0004 — The dev-dispatch ceiling is `opus`; the Fable-class model is the planning and review tier

- **Status:** Accepted (2026-09-12)
- **Deciders:** Michel Abboud (standing doctrine 2026-08-28 and 2026-09-01: "Fable for planning and code review, not dev"; global rule 19a; his word 2026-09-12: "Fable is never for dev as we said, just code review"), executed by Claude (Fable)

## Context

`route-language-task` maps a 1–10 complexity score onto three dev bands — haiku, sonnet, opus — and ADR 0003 added a per-language floor. The harness's `Agent` tool now also accepts `model: "fable"` (Claude Fable 5.1, the Mythos-class tier above Opus). Nothing in the skill said what a dispatcher should do with that option, and the obvious reading — "a 10 goes to the strongest model there is" — is the wrong one.

Michel's global rule 19a keeps two rosters apart. Implementation runs on the lowest capable dev-lane model, up-tiered on sight for hard domains, with `opus` as the strongest dev-lane model. Planning, design and review always run on the strongest model available, and "a model I have reserved for planning and review never runs a dev lane." His standing order to the fleet says the same in fewer words, and he restated it on 2026-09-12 when asked whether a score of 10 should select Fable.

## Decision

- **The dev bands end at `opus`.** A score of 9–10 selects `opus` at maximum effort, not a bigger model.
- **The Fable-class model is the planning and review tier.** It writes the design, decides the ADR, splits a 9–10 task into pieces that score 8 or less, and reviews the result of any lane that ran at 7 or above or touched unsafe, concurrency or security. It is never passed as `model:` to a language agent.
- **An `ESCALATE:` from an agent on `opus` goes up, not sideways.** It reaches the planning and review tier with the evidence — never another `opus` dispatch of the same task, never `fable` running the lane.
- **The validator enforces it.** `scripts/validate-frontmatter.mjs` keeps `fable` out of `VALID_MODELS` on purpose; an agent declaring it fails `npm run validate`. That is the mechanical form of this decision.

## Alternatives rejected

- **Score 10 → `fable`.** The top model is the scarcest and the most expensive per token; a lane that both writes and judges its own code loses the second pair of eyes; and it contradicts rule 19a's roster split. The one thing a 10 needs more than a bigger executor is a better plan.
- **`fable` as the escalation target after an `opus` `ESCALATE:`.** Re-running the same lane one tier up is the pattern rule 19a caps at the strongest *dev-lane* model. Above that the answer is a design or a split, not a retry.
- **Leave the skill silent.** The `Agent` enum lists `fable`; a dispatcher reading the enum and not the rules would pick it for a hard task. Silence is a decision by default, and the wrong one.

## Consequences

- `route-language-task` 1.0.2 records the ceiling and what sits above it. `rust-expert` 3.0.0 already says "on opus there is no higher tier to bounce to — hand the evidence up" and is unchanged.
- The fifteen other language agents keep the universal bands; their descriptions need not mention the ceiling because the skill is the single source of truth (pattern B).
- Cost: nothing new per dispatch. A 9–10 task without a design pays for one planning pass on the top tier before the `opus` lane — the spend rule 19a wants.
- Extends ADR 0003; supersedes nothing.
