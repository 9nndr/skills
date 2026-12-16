---
title: teaching
summary: The bad/good pairs in teaching/, one row per folder. Each bad half has one fault and is named for the gate line it raises.
---

# Teaching pairs

`teaching/` holds eighteen pairs, one per gate line. Each folder is named for the line its `bad/` half raises. A half is a slice of an eve project (an `agent/` tree, sometimes `evals/`), because the gate reads a file's slot from its path. The two halves are the same code with one thing wrong in `bad/`, named in a comment on its first line. Use a pair to diagnose a fault in your own project; start new work from the gold in `examples/`, never from a bad half.

The pairs are the gate's tests: `node scripts/eve-check.mjs --self-test` checks that every `bad/` raises its folder's line and no other, and that every `good/` raises nothing. For `placeholder-auth` and `dev-only-auth` it also checks that the `bad/` half only warns under `--gate` and fails under `--ship`. The `good/` halves of `unmemoized`, `stale-api` and `channel-kind` hold the near misses the line must not catch: a dynamic tool whose `execute` fetches, a local `approvalKey` and another service's `"turn.completed"`, and the prefixed `channel:slack`. Every `good/` half typechecked against eve 1.7.0.

## Never intentional

| Failure | Look at | Correction |
|---|---|---|

| `teaching/unmemoized` | `await fetch(url)` straight inside `defineDynamic` | The same fetch inside `ctx.memo(ctx.session.id, ...)` |
| `teaching/memo-definition` | `defineInstructions(...)` returned from the memo callback | The text memoized, the definition built outside |
| `teaching/bare-tool-name` | `toolName === "delete_issue"` | `toolName.endsWith("__delete_issue")` |
| `teaching/reserved-name` | `agent/tools/eve__lookup.ts` | `agent/tools/lookup_order.ts` |
| `teaching/stale-api` | `compaction: { thresholdPercent: 0.7 }` | `compaction: { threshold: 0.7 }` |
| `teaching/channel-kind` | `ctx.channel.kind !== "slack"` | `isChannel(ctx.channel, slack)` with the channel imported |
| `teaching/bare-succeeded` | An eval whose one assertion is `t.succeeded()` | `t.calledTool(...)` and `t.check(turn.reply, includes(...))` added |
| `teaching/judge-no-threshold` | `t.judge("...")` with nothing chained | `.atLeast(0.8)` |

## Warnings

| Failure | Look at | Correction |
|---|---|---|
| `teaching/dynamic-await` | `await fetchPlan(...)` outside a memo | The call inside `ctx.memo` |
| `teaching/top-level-import` | `import Stripe from "stripe"` at the top of a tool | `await import("stripe")` inside `execute` |
| `teaching/open-tool` | `send_invoice` with no `approval` | `approval: always()` |
| `teaching/twice-fired` | A `POST` with no key | An `idempotency-key` header built from the invoice id |
| `teaching/open-connection` | A connection with only `url`, `description` and `auth` | `tools.allow` and an `approval` policy |
| `teaching/open-route` | `send(body.message, { auth: null })` | `routeAuth(request, auth)`, its result passed as `auth` |
| `teaching/placeholder-auth` | `placeholderAuth()` last in the `auth` list (fails under `--ship`) | `jwtHmac({...})` first, the placeholder deleted |
| `teaching/dev-only-auth` | `auth: [localDev()]` (fails under `--ship`) | `auth: [vercelOidc(), localDev()]` |
| `teaching/hand-rolled` | `defineChannel` in `agent/channels/slack.ts` | The file `eve add channel/slack` writes |
| `teaching/no-evals` | A project with `package.json` and no `evals/` | `evals/evals.config.ts` and one eval |
