# Handover: refund_charge

A gold handover for the `add` job, in the Output format of the skill. The project is invented; the lines show the shape, with the evidence a real run pastes.

Added the tool `refund_charge` to the refund desk agent, with its approval, its idempotency key and two evals.

- Version: eve 1.7.0 installed, 1.7.0 latest on npm.
- Read: `tools/index.mdx`, `human-in-the-loop.md`, `evals/index.mdx`.
- `agent/tools/refund_charge.ts`: gated by `approval: always()`, keyed by `refund:<session>:<charge>:<amount>` sent as Stripe's idempotency key.
- `agent/channels/eve.ts`: the product's JWT first, then `vercelOidc()`, then `localDev()`.
- `evals/refund/waits-for-approval.eval.ts`, `evals/refund/asks-for-the-charge.eval.ts`.

Gate: eve-check passed

Ran:

- `npm run typecheck`: exit 0.
- `npm exec -- eve info --json`: `status: "ready"`, 0 errors, `refund_charge` listed.
- `npm exec -- eve build`: exit 0.
- Turn over HTTP on port 2317: `call.requested` for `refund_charge`, then `turn.paused` on the approval. Denied it; `turn.settled` with `outcome: "completed"`. Dev server stopped by PID.
- `npm exec -- eve eval --strict`: exit 0, 2 of 2.

Warnings left: none.

Not verified: an approved refund against live Stripe (the turn was denied on purpose), the JWT authenticator against a token from the real sign-in service, and the deployed agent, which nobody asked to deploy.
