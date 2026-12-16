---
title: gates
summary: What an eve agent leaves open unless code closes it (tool approval, connection tools, route auth, sandbox egress), which approval helper to pick, and how a connection policy and an auth walk are written.
---

# Gates

eve's own docs say it plainly: unless you configure stricter controls, tools run without approval where approval is omitted, and sandbox egress is not deny-all. The model following its instructions is not a gate. Pages: `human-in-the-loop.md`, `guides/auth-and-route-protection.md`, `concepts/security-model.md`, `connections/index.mdx`, `sandbox/index.mdx`.

## Open by default

| Surface | The default | Close it with |
|---|---|---|
| A tool with no `approval` | `never()`: it runs with nobody asked | `approval` on the tool, or an agent-wide `approval` in `agent/agent.ts` |
| A connection with no `approval` | Every tool the server lists can run | `tools: { allow: [...] }` and an `approval` policy |
| Built-in `bash`, `write_file`, `edit_file`, `web_fetch` | On | Wrap, restrict or disable each one the job does not need; `defaultTools: false` drops the set |
| The eve HTTP channel | Closed in production, by the scaffold's `placeholderAuth()`: every browser request gets 401 | An authenticator of your own, first in `auth` |
| A custom channel route | Whatever the handler does. `send(message, { auth: null })` starts a session with no caller | `routeAuth(request, auth)` from `eve/channels/auth`, and pass its result as `auth` |
| Who may use an existing session | Not checked. Route auth admits a caller to the route, and eve keeps no per-session access list | Your own check on `ctx.session.auth.current` |
| Sandbox network | Not deny-all | `environment.open({ networkPolicy: "deny-all" })`, or the provider's allow list |
| A subagent | Delegation is not an approval boundary | The same `approval` on its tools; an agent-wide policy applies to it too |

## Which approval

Gate every tool that charges, sends, posts, publishes, deletes, deploys or writes outside the process. Import the helpers from `eve/tools/approval`.

1. Read-only and reversible: omit `approval`. Stop.
2. A person must see every call: `always()`.
3. One yes covers the session, whatever the later inputs: `once()`. It is consent, never authorization: `once()` approves a refund of 5 and then lets a refund of 5,000 through. Where the input matters, use 2 or 4.
4. It depends on the input (an amount, a tenant, a name): a policy function that returns `"user-approval"`, `"not-applicable"`, `"approved"` or `"denied"`. Handle `toolInput === undefined`.
5. Routine calls pass and unclear ones ask: `auto()`. It sends the tool name and input to a decision model's provider.
6. One rule for every call in the agent: `approval` in `agent/agent.ts`. It adds gates and never removes one.

A policy's last line returns `"user-approval"`. A policy that ends in `"approved"` or `"not-applicable"` lets through every case its author did not think of.

A call waiting for approval has not started, and a denied call never runs. A markdown schedule's session has no channel, so nobody can be asked: a tool that needs approval fails that session instead of waiting. Decide which calls a schedule may make without a person, and write that into the policy by checking `session.auth.current` for the app caller (`human-in-the-loop.md`, Skipping approval for schedule-dispatched turns).

## A connection's policy

The policy receives `{ session, toolName, toolInput, toolAnnotations, callId, abortSignal }`.

- `toolName` is qualified: `<connection>__<tool>`, such as `tracker__delete_issue`. `toolName === "delete_issue"` is never true, the policy falls to its default, and the delete runs. Match with `toolName.endsWith("__delete_issue")` or the full name.
- `toolInput` is the model's raw input, `undefined` when it is not an object. Read nested fields with `?.`.
- `toolAnnotations` (`readOnlyHint`, `destructiveHint`) come from the server and are `undefined` when it declares none. Trust them as far as you trust the server, and keep a fallback that asks.
- Prefer `tools.allow` to `tools.block`: a server that adds a tool next month adds it to a block-listed connection.

Start from `examples/tracker-connection`.

## The auth walk

`auth` on `eveChannel()` is a list eve walks in order. An entry returns a `SessionAuthContext` (accept), `null` (skip to the next), or throws an `HttpError` (reject). If every entry skips, the request gets 401.

1. Your own authenticator first: a custom `AuthFn` that maps your session, API key or JWT to `{ authenticator, principalId, principalType, attributes }`, or a helper: `jwtHmac()`, `jwtEcdsa()`, `oidc()`, `httpBasic()`.
2. `vercelOidc()` next, when the agent runs on Vercel. Off Vercel, leave it out.
3. `localDev()` last. It accepts a request only inside `eve dev` or `vercel dev`, and it is safe to leave in.
4. `placeholderAuth()` deleted before the agent is deployed. It is the scaffold's working default until you choose real auth, so `eve-check --gate` only warns about it; `--gate --ship` fails. `none()` only for a public demo with no side-effecting tool.

A list that holds only `localDev()` deploys an agent that answers 401 to everyone (`dev-only-auth`, a warning under `--gate` and a failure under `--ship`). Per-user connections need a caller whose `principalType` is `"user"`, so a custom `AuthFn` for signed-in people returns exactly that. Signing keys and passwords stay in environment variables.

`GET /eve/v1/info` returns the authored instructions, so it serves operators only. Tool stubs for evals need `allowToolStubs: true` from the route auth result; a wrapper that grants it around `localDev()` alone grants it nowhere in production.

Start from `examples/refund-desk/agent/channels/eve.ts`.

## Secrets and what tools return

- Keys are read from `process.env` inside the function that uses them. None in source, none in instructions or skills, none in `--answer`.
- A tool returns the fields the model needs. No tokens, no whole customer records: the return value enters the conversation history and every later model call.
- The model never sees a connection's URL or token. Keep it that way: do not echo either from a tool.
