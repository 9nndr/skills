---
title: sources
summary: What is Vercel's and what is this skill's, the eve version and date it was written against, the licence, what was observed and what is unverified.
---

# Sources

## What is whose

eve is Vercel's: the npm package `eve`, its CLI and its documentation, published under Apache-2.0 at `github.com/vercel/eve`. Vercel also publishes its own agent skill named `eve`, which tells an agent to read the docs bundled with the package. That skill is linked beside this one and is never copied here.

This skill is Harshit Khemani's reading of eve. Vercel did not write or endorse it. Every sentence, example and check here was written fresh. No file from the eve repository or its templates is reproduced; the examples were written for this skill and then proven against the package.

What this skill adds to the docs: the order of the decisions, the five named failures, gold examples, teaching pairs, a gate over a project's files, and a verification pass that ends in a real turn. What it leaves to the docs: every import path, option, route and limit. Each reference names the bundled page it draws on.

## Version

Written against: eve 1.7.0, December 2026.

The gate reads that line and compares it with the project's installed version. When the installed docs and this skill disagree, the docs win, and the mismatch is appended to [gotchas](gotchas.md).

## Read

- The docs bundled with eve 1.7.0 under `node_modules/eve/docs/`: the primary source for every API name here.
- The scaffold `npx eve@latest init` writes, including its `AGENTS.md`.
- The eve repository's issue tracker, for the sharp edges below.

## Run, on 3 December 2026

On Windows 11, Node 26.1.0, eve 1.7.0, in a freshly scaffolded project:

- The three gold examples together: `npm run typecheck` exit 0; `eve info --json` reported `status: "ready"` with 0 errors and 0 warnings and listed `refund_charge`; `eve build --skip-sandbox-prewarm` exit 0.
- Every `good/` teaching half: `tsc` exit 0.
- `eve dev --no-ui`, the ready line, `GET /eve/v1/health`, `POST /eve/v1/session` (202) and the stream route, with no model credential. The stream ended as [verifying](verifying.md), No model credential, describes.
- `eve registry search channel --json`, for the list of native channels behind the gate's `hand-rolled` line.

## Not verified

- No turn was completed by a model, and no eval was run: the machine had no AI Gateway credential. The eval files typecheck; whether their assertions pass on a live model is unknown.
- The approval option ids `approve` and `deny` used in the eval and in the HTTP recipe come from the docs' examples and were not exercised.
- `eve deploy`, `eve start`, the Postgres world, Vercel Sandbox and Docker sandbox were not run.
- The stream of a completed turn was not observed; the event table is from `concepts/sessions-runs-and-streaming.md`.
- The gate's `hand-rolled` list is the registry on one day. The registry is the truth.

## Sharp edges, from the eve issue tracker

Taken from one reading of the tracker on 3 December 2026. None was reproduced for this skill. An issue number is a pointer, never a promise that the behaviour still holds: check the installed version.

| Issue | What it says | Where this skill carries it |
|---|---|---|
| #6987 | `defineInstructions` wrapped in `ctx.memo` fails every turn | `memo-definition` |
| #7092 | A crash replay repeated an external POST that had no idempotency key | `twice-fired`; [durability](durability.md) |
| #6888 | Memory's default `supersede: "hide"` breaks sessions on a model with signed thinking | Read `memory/index.mdx` before adding memory |
| #6131 | `fileMemory()` on Vercel needs a Blob store, and fails each turn without one after a green build | [shipping](shipping.md), check 10: run a real turn |
| #6966 | Skill files are not reinstalled when a session's sandbox is recreated | Not carried |
| #7193 | `eve dev` mounts a local self-modification extension by default | `eve dev --no-default-extensions` when that matters |
| #6122 | `eve add --non-interactive` does not print clean NDJSON on stdout | Read its exit code, then its last event |
| #3782 | An old `eve dev` failed on Windows on a path with a colon | Closed; listed for the search term |

## Left out, and why

| In eve | Here | Why |
|---|---|---|
| The whole API surface | Only what a decision turns on | It changes between releases, and the bundled docs are exact |
| Chat UI and `useEveAgent` | Nothing | Interface work belongs to other skills |
| Each messaging channel's setup | The rule to install it from the registry | The registry item carries the setup |
| Benchmarks | Nothing | They measure the harness, not how to author |
