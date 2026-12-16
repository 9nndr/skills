# 0003 — rust-expert dispatches on `opus` by default

- **Status:** Accepted (2026-09-12)
- **Deciders:** Michel Abboud (global rule 19a, installed 2026-09-08; "fix the skill", 2026-09-12), executed by Claude (Fable)

## Context

The A+B+C routing design (2.11.0, 2026-05-08) gives every language agent the same universal bands — haiku 1–3, sonnet 4–6, opus 7–10 — with `model: sonnet` as the frontmatter default. Each agent self-assesses and halts when a task exceeds the band it was invoked on: a circuit breaker, not a router.

Michel's global constitution (rule 19a) names Rust — with C/C++, unsafe code, security and concurrency — as a domain that "skips the low tier and goes straight to the strongest dev-lane model on the first dispatch", because a wrong cheap answer there costs more than the model it saved. The 2026-09-12 currency review of `rust-expert` (`Fabulous/docs/reviews/2026-09-12-rust-expert-agent-currency-review.md`, finding E8) found the agent's sonnet default contradicting that rule.

## Decision

`rust-expert` sets `model: opus` and says so in its description (pattern A). The rubric stays; what the score drives changes:

- on `opus`: 1–3 normal effort, 4–6 raised reasoning effort, 7–10 maximum effort with the drivers announced;
- on `sonnet`, which only an orchestrator can choose: 1–3 proceeds, anything higher halts with `ESCALATE:`;
- `haiku` is never a valid dispatch for Rust.

`route-language-task` records the per-language floor so the dispatcher (pattern B) and the agent (pattern C) agree. Only `rust-expert` changes under this decision; the other fifteen language agents keep the universal bands.

## Alternatives rejected

- **Keep sonnet and rely on the circuit breaker.** The breaker fires after a real attempt; on lifetimes, `Pin` and memory ordering that attempt has already spent the tokens and may have produced plausible but unsound code. Rule 19a rejects exactly this.
- **Raise every language agent to opus.** Unjustified for Python or CSS work and contrary to rule 19a's "lowest capable model" default for implementation.
- **Change the universal thresholds.** The bands fit most languages; here the domain, not the score, is the driver.

## Consequences

- Rust tasks cost more per invocation and are right more often on the first pass; the halting protocol on opus reads "there is no higher tier — bring evidence".
- A dispatcher must not down-tier Rust below a score of 3, and never to haiku.
- `security-expert` and any agent doing concurrency or unsafe work are candidates for the same floor; that is a separate decision (`BACKLOG.md`).
