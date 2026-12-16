# HANDOFF — claude-code-helper

**Current seam tape:** [`docs/handoffs/2026-09-12-fable-rust-expert-v3-rewrite.md`](docs/handoffs/2026-09-12-fable-rust-expert-v3-rewrite.md) (2026-09-12).

**Where we are (2026-09-12):**

1. `main` at 2.11.16 (`checkpoint/2.11.16`), clean; rust-expert 3.0.0 and route-language-task 1.0.2 (the dev-dispatch ceiling, ADR 0004) shipped and installed to `~/.claude`. The tape's addendum covers 2.11.16.
2. Verification is local (`npm run validate`, `npm run test:scripts`, `npm run lint`); both GitHub workflows were already red before this task (`BACKLOG.md`).
3. Next: the failing workflows and the refresh-CI version hygiene, then the other language agents' model floors at Michel's word.
