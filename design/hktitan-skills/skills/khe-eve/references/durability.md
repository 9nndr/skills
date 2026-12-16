---
title: durability
summary: What runs how many times in an eve agent, and the three things the author owes because of it: memoized reads, keyed effects, and names that do not move under work in flight.
---

# Durability

A session is one durable workflow. It survives a crash, a timeout and a deploy by replaying from its last checkpoint, and the price is that your code runs more often than it reads. Pages: `concepts/execution-model-and-durability.mdx`, `guides/dynamic-capabilities/index.md`, `tools/index.mdx`.

## What runs how many times

| Code | Runs |
|---|---|
| The top level of a static instruction or skill module | Once, at build |
| The top level of a tool, connection, hook, channel or dynamic module | At build, and again in every runtime process |
| A `defineDynamic` function | Before every model call. A turn with 20 model calls runs it 20 times, and again after a sign-in, an approval or a cold start |
| A `ctx.memo(key, fn)` callback | Once per key, and again after a deployment change, a skipped branch or an interrupted step |
| A tool's `execute` | Inside the step that started it. An interrupted step runs again |
| The body of a workflow tool | Replays from the top on every resume after a wait |
| A hook handler | Once per event; some handlers for one event can have run when others have not |
| A dynamic schedule's `run` | At least once per firing |

eve never retries a tool that throws. The model can: it makes a fresh call with a new call id.

## Reads: memoize

Anything inside `defineDynamic` that leaves the process (an HTTP call, a query, an SDK call, a read from the sandbox) goes in `ctx.memo`. Left outside, it makes every model call wait on it and draws on the service's rate limit each time.

The key sets how long the answer stays fixed. It is a lifetime, never a dependency list.

| Key | The read runs |
|---|---|
| `ctx.turn?.id ?? null` | Once per turn |
| `ctx.session.id` | Once per session, until a deployment change |
| A caller or tenant id | When that id changes |

- A memo saves plain JSON, at most 1 MB per result. Build the definition outside it: `defineInstructions(...)`, `defineTool(...)` and a connection returned from a memo have lost what eve recognises them by, and the turn fails.
- Two memos in one function take distinct keys, written as tuples: `["plan", tenantId]`, `["flags", ctx.turn?.id ?? null]`. A reused key throws.
- A memo is a cache. A deployment change discards it, so it is never the record that an effect happened.
- Key a dynamic tool's memo on the turn or the session. A key that changes inside a turn makes eve refuse an approved call after a restart.

## Effects: key them

Recovery does not make an effect happen once. Three ways it happens twice: the call's start was not saved before the crash; the call was reported interrupted after it took effect, and the model called again; the world redelivered a step while the first attempt was still running.

For every tool that charges, sends, posts, deletes or writes outside the process, use the strongest of these the service supports:

1. A stable idempotency key sent to the upstream API.
2. A unique operation recorded before the write, and checked on every attempt.
3. Human approval, when a person must authorize each execution.

Approval is the third, never a substitute for the first two: an approved call whose network result was unclear gets called again.

Build the key from the operation, not from the attempt. `ctx.callId` is stable when eve re-runs the same call and new when the model calls again, so a key made only of it stops a replay and not a repeat. `refund:${ctx.session.id}:${chargeId}:${amountCents}` stops both.

| Surface | The key |
|---|---|
| A tool's upstream write | Built from the operation's own identity, as above |
| `ctx.to(channel, target).send(...)` | `idempotencyKey` that includes `ctx.session.id`: the target dedupes keys from every sender |
| A memo callback that must call out | The `idempotencyKey` the callback receives |
| A connection tool | `callId` inside `toolCall.providedArguments` |
| A dynamic schedule | `occurrence.executionId` plus the resource |
| A message sent to a session over HTTP | `idempotencyKey` in the request body, 1 to 256 characters |

Side effects never go in a `defineDynamic` function or a memo. They go in tool execution or a hook.

A workflow tool's body replays, so it stays deterministic: clocks, randomness, `process.env` and I/O go in `"use step"` functions, and a value needed after a wait is held in a local variable.

## Names: do not move them under live work

eve finds saved work by the names in your files.

| Renamed or moved | What happens to work in flight |
|---|---|
| A workflow tool's file or its entry function | It becomes a new workflow. A run that resumes where the old one is gone fails |
| A schedule file | A new schedule; the old one's history does not follow |
| A `defineState` key | The next deployment drops the value and logs the unknown key |
| A dynamic tool, connection or subagent while a call waits for approval | The call fails with "tool changed since it was offered", and the model asks again |

Before renaming any of these in a deployed agent, say so and ask: the choice is to wait for sessions to drain, or to accept the orphaned runs.

A deploy moves only idle sessions. A session with an open turn, a pending approval, queued messages or active tasks stays on the deployment that holds it. On Vercel a run executes only on the deployment that started it, so a deployment deleted by a retention policy takes its live sessions with it: keep deployments for longer than sessions stay open (an idle session completes after 30 days unless `limits.sessionTimeoutMs` says otherwise).

On every world except Vercel Workflow, only the eve version that started a session can resume it. An eve upgrade there strands every open session with `409 session_stranded`. That is why this skill never upgrades eve unasked; see [staying-current](staying-current.md).
