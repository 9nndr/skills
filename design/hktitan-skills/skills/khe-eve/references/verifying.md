---
title: verifying
summary: The verification loop with its exact commands, cheapest first: the gate, typecheck, eve info, eve build, a headless dev server, one real turn over HTTP with the stream events that mean finished, failed and paused, then evals.
---

# Verifying

An eve change is proven by a turn that ran. Everything before the turn is cheap and catches a different class of fault, so run it in this order and stop at the first failure. Pages: `reference/cli/index.md`, `channels/eve.mdx`, `concepts/sessions-runs-and-streaming.md`, `evals/index.mdx`, `evals/running.mdx`.

| Step | Command | Proves | Does not prove |
|---|---|---|---|
| 1 | `node <skill>/scripts/eve-check.mjs . --gate` (add `--ship` for a deployed project, or when `ship` runs this loop) | None of the static faults in [verify](verify.md); with `--ship`, also no placeholder or `localDev()`-only route auth | Anything that needs the code to run |
| 2 | `npm run typecheck` | Types | That eve discovers the files |
| 3 | `npm exec -- eve info --json` | Discovery: `status` is `"ready"`, `diagnostics.errors` is 0, and your tool, skill or channel is listed | That it compiles |
| 4 | `npm exec -- eve build` | It compiles and bundles | Types: `eve build` does not type-check, so a type error builds and fails at run time |
| 5 | `eve dev --no-ui` and one turn over HTTP | The agent accepts a request and settles a turn | That the reply is right |
| 6 | `npm exec -- eve eval --strict` | The asserted behaviour, on a live model | Production auth, deploy config |

Steps 1 to 4 need no model credential. Steps 5 and 6 do.

## The dev server, headless

`eve dev` opens a terminal UI and needs a TTY. In an agent session run it with `--no-ui` in a background process you control, and wait for the one line it prints when it accepts requests:

```text
[DEV] ready at http://127.0.0.1:2000
```

Never sleep a fixed time instead. If startup fails, the process exits non-zero without printing the line.

```bash
npm exec -- eve dev --no-ui --port 2317 > eve-dev.log 2>&1 &
pid=$!
until grep -q '^\[DEV\] ready at ' eve-dev.log; do
  kill -0 "$pid" 2>/dev/null || { cat eve-dev.log; exit 1; }
  sleep 0.5
done
```

Stop it by PID when the turn is read, never by process name. On Linux and macOS that is `kill "$pid"`. On Windows under Git Bash, `$!` is the shell wrapper and not the server, so take the PID that listens on the port:

```bash
pid=$(netstat -ano | grep ':2317 ' | grep LISTENING | awk '{print $5}' | head -1)
taskkill //PID "$pid" //T //F
```

Pick a port (`--port`) instead of the default 2000 so a dev server the user has open is left alone.

## One real turn over HTTP

`localDev()` admits a caller on the same machine, so no header is needed against `eve dev`.

```bash
curl -s http://127.0.0.1:2317/eve/v1/health
# {"ok":true,"status":"ready",...}

curl -s -X POST http://127.0.0.1:2317/eve/v1/session \
  -H 'content-type: application/json' -d '{"message":"<a request that exercises the change>"}'
# 202 {"ok":true,"sessionId":"session_...","deliveryId":"..."}

curl -s -N -m 120 http://127.0.0.1:2317/eve/v1/session/<sessionId>/stream > turn.ndjson
```

The stream is NDJSON, version 27 (header `x-eve-stream-version: 27`). A line is `{"at":...,"facts":[{type, scope, data}]}`, a `{"progress":...}` record, or a transport line such as `{"$eve":"heartbeat"}`. Read it for these:

| Event | Means |
|---|---|
| `turn.settled` with `data.outcome: "completed"` | The turn finished |
| `content.completed` with `data.phase: "reply"` | The reply text, in `data.value` |
| `call.requested` whose `capability` names your tool, then the `call.settled` for that call with `outcome: "completed"` | The tool ran |
| `turn.paused`, after `interaction.opened` | The turn waits for a person: an approval, a question or a sign-in |
| `turn.settled` with `outcome: "failed"` or `"cancelled"` | The turn did not finish; `error.code` and `error.hint` say why |
| `session.ended` with `outcome: "failed"` | The session is over; its `error` carries the cause |
| `{"$eve":"stream.ended"}` | The stream is over for good |

The turn passed when the stream holds a `turn.settled` with `outcome: "completed"`, a non-empty reply, and the `call.requested` and `call.settled` pair for the capability you changed. A turn that parks on an approval you added is also a pass for the gate: answer it to see the rest.

```bash
curl -s -X POST http://127.0.0.1:2317/eve/v1/session/<sessionId> \
  -H 'content-type: application/json' \
  -d '{"answers":[{"interactionId":"<from interaction.opened>","optionId":"approve"}]}'
```

Never send `message` and `answers` in one body.

## No model credential

A string model id goes through the AI Gateway, which needs `VERCEL_OIDC_TOKEN` or `AI_GATEWAY_API_KEY` in `.env.local`. `eve link` (or `vercel link` and `vercel env pull`) writes it; the OIDC token expires, so pull again when auth errors appear.

Without one, the turn ends without a reply. On eve 1.7.0 the stream held `turn.settled` with `outcome: "cancelled"` and `session.ended` with `outcome: "failed"`, `error.code: "MODEL_CALL_FAILED"` and `error.message: "AI Gateway received no credentials."`

That result is **inconclusive for the model**, never a pass and never a fault in the change. Report it in those words: what steps 1 to 4 proved, that the server accepted the request, that no model call was made, and the one command the user runs to fix it (`npm exec -- eve link`). Never ask for a key in chat and never write one into a file.

## What eve dev cannot show

- Schedules never fire on their cadence in `eve dev`. Fire one by name: `curl -X POST http://127.0.0.1:2317/eve/v1/dev/schedules/<name>`, then read each returned session's stream.
- Production auth. `localDev()` is the only caller you can be locally, so a per-user connection fails with `principal_required` however right the code is.
- A turn sent while the dev server is still installing an optional dependency can sit with only heartbeats. If a stream shows nothing but `{"$eve":"heartbeat"}` for 60 seconds, read `eve-dev.log`, then send the turn again in a new session.

## Evals

An eval sends real messages to a real agent server and grades what happened. Write one for every capability you add, in `evals/<area>/<what-it-proves>.eval.ts`; the path is its id, so never set `id` or `name`. `evals/evals.config.ts` must exist, even when it is `defineEvalConfig({})`.

Every eval holds all three:

1. **A behaviour check**: `t.calledTool(name, { input, count })`, `t.notCalledTool(name)`, `t.awaitingInput()`, `t.toolOrder([...])`.
2. **A content check**: `t.check(turn.reply, includes(...))` or `equals(...)` from `eve/evals/expect`. `matches()` takes a schema, not a RegExp; `includes()` takes either.
3. **A judge only for what the first two cannot say**, always with a bar: `t.judge("...").atLeast(0.8)`. A judgment with no threshold is recorded and never fails.

`t.succeeded()` alone proves that a turn ended. It says nothing about what the agent did.

```bash
npm exec -- eve eval --strict
```

Exit code 0 means every eval passed its gates and, under `--strict`, its soft thresholds; 1 means one failed; 2 is a configuration error. A failed run writes each session's events under `.eve/evals/<timestamp>/`: read them before guessing. A side-effecting tool is tested up to its approval card (`status: "pending"`), then denied, as in `examples/refund-desk/evals/refund/waits-for-approval.eval.ts`; a tool stub replaces the call when the eval must go past it, and stubs need `allowToolStubs` from route auth (`evals/tool-stubs.mdx`).

After a deploy, the same evals run against it: `npm exec -- eve eval --strict --url https://<host>`.
