---
title: verify
summary: The last pass before handing over an eve change: yes or no questions answered from what you ran, every gate line, what the gate cannot see, and what to do for each symptom.
---

# Verify

Answer each from what you ran or opened in this session, never from the code you wrote or from memory. Every answer names the command and its last line.

1. Did you read the installed eve version and compare it with npm, and say so?
2. Did you read the bundled page for each thing you wrote, in this session?
3. Does `eve-check.mjs . --gate` end `eve-check passed`, and is every warning it printed answered by name? For a project that is deployed or about to be, does `eve-check.mjs . --gate --ship` end `eve-check passed` too?
4. Did `npm run typecheck` exit 0? (`eve build` does not type-check.)
5. Does `eve info --json` report `status: "ready"`, 0 errors, and the thing you added?
6. Did `eve build` exit 0?
7. Did a turn that exercises the change run over HTTP, and does its stream hold `turn.settled` with `outcome: "completed"` and the call you expected? If no model credential exists, did you report "inconclusive for the model" and not a pass?
8. Is there an eval for the change with a behaviour check and a content check, and did `eve eval --strict` exit 0?
9. For every tool that writes outside the process: which line gates it, and which line keys it?
10. Is the dev server you started stopped, by PID?
11. Did you upgrade eve, rename a workflow tool, a schedule or a state key, deploy, or commit? Only if the user asked in this session.

## Gate lines

Never intentional. `--gate` fails on any.

| Line | Means | Do |
|---|---|---|

| `unmemoized` | `fetch()` or `getSandbox()` inside `defineDynamic`, outside `ctx.memo` | Move it into `ctx.memo(key, fn)`; [durability](durability.md), Reads |
| `memo-definition` | A `define*()` value built inside a memo callback | Memoize the data, build the definition outside |
| `bare-tool-name` | A connection policy compares `toolName` with a name that has no `<connection>__` prefix | `toolName.endsWith("__name")`; [gates](gates.md), A connection's policy |
| `reserved-name` | A tool, skill, connection or subagent named `eve` or `eve__*` | Rename the file or folder |
| `stale-api` | A name eve 1.0 removed | The replacement the line prints; [staying-current](staying-current.md), Names that are gone |
| `channel-kind` | `ctx.channel.kind` compared with a string | `isChannel(ctx.channel, importedChannel)` from `eve/channels` |
| `bare-succeeded` | An eval that asserts nothing beyond `t.succeeded()` | Add a behaviour check and a content check; [verifying](verifying.md), Evals |
| `judge-no-threshold` | `t.judge(...)` with no bar | `.atLeast(0.8)` or `.gate(0.9)`, set against your own examples |

Warnings. They do not fail `--gate`. Each one is fixed, or named in the handover with the reason it stays. The two marked "ship" fail `--gate --ship`: the scaffold's placeholder and a `localDev()`-only list are the working default while the agent runs under `eve dev`, and wrong once it is deployed or about to be.

| Line | Means | Do |
|---|---|---|
| `dynamic-await` | An `await` inside `defineDynamic`, outside a memo | If it leaves the process, memoize it. If it is local and cheap, say so |
| `top-level-import` | A package imported at the top of a tool file | `await import()` inside `execute`, unless the package is small and every turn uses it |
| `open-tool` | A tool that looks side-effecting and has no `approval` | Add the approval, or say why nobody needs to be asked |
| `twice-fired` | A tool that looks side-effecting and carries no idempotency key | Key it, or name the check-before-act the gate could not see |
| `open-connection` | A connection with no `approval` and no allow list | Add both, or say that every tool on the server is read-only |
| `open-route` | `none()` or `auth: null` in a channel | Authenticate, or name the caller that is meant to be anonymous |
| `placeholder-auth` (ship) | `placeholderAuth()` is still in a channel file | Put your own authenticator first in `auth` and delete it; [gates](gates.md), The auth walk. Under `--gate`, name it in the handover with what it blocks |
| `dev-only-auth` (ship) | The eve channel's only authenticator is `localDev()` | Add the production authenticator, or say the agent is never deployed |
| `hand-rolled` | A hand-written channel for a service the registry ships | `eve add channel/<name> --non-interactive`, or say what the shipped one lacks |
| `no-evals` | A project with no eval | Write one for the change you made |

`eve-version:` prints the installed version, the version this skill was written against and the latest on npm. It never fails the gate.

## What the gate cannot see

It reads text. It never typechecks, builds, starts or calls the agent, so it cannot tell that a turn completes, that an idempotency key is stable, that a policy returns the right status, or that an `AuthFn` verifies anything: it sees that the words are there. It does not follow I/O into a helper (`dynamic-await` is the nearest it gets), does not read `agent/lib`, and knows nothing of sandbox policy, secrets, or a rename that orphans work in flight. Passing is necessary, never sufficient: questions 4 to 9 are answered by running things.

`--ship` is the gate for the `ship` job and for `verify` on a project that is deployed or about to be: it adds `placeholder-auth` and `dev-only-auth` to what fails.

`eve-check inconclusive` means it could not look: no `agent/` folder, no source under it, or a file it could not read. That is never a pass.

## Symptoms

| You see | Do |
|---|---|
| A 401 from the deployed agent on every request | `placeholder-auth` or `dev-only-auth`, which `--gate --ship` fails before it happens; [gates](gates.md), The auth walk |
| The external API was called twice for one request | `twice-fired`; [durability](durability.md), Effects |
| Every model call in a turn is slow by the same amount | `unmemoized` or `dynamic-await`; [durability](durability.md), Reads |
| A destructive connection tool ran without a card | `bare-tool-name`, or a policy that ends in `"not-applicable"` |
| The turn fails with "returned an unbranded value" | `memo-definition` |
| A hook that filters by channel never runs | `channel-kind` |
| The stream shows only heartbeats | The dev server is still preparing; read its log and send the turn again in a new session |
| `MODEL_CALL_FAILED`, "AI Gateway received no credentials." | No model credential; inconclusive for the model. `npm exec -- eve link` |
| `409 session_stranded` after an upgrade | The session started on another eve version; [staying-current](staying-current.md) |
| `principal_required` from a connection | A per-user connection ran with no signed-in person; [deciding](deciding.md), Whose credential |
| The schedule never fired locally | `eve dev` never fires schedules; use the dev dispatch route in [verifying](verifying.md) |
