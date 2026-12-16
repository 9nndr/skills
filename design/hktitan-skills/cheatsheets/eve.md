# eve Cheatsheet

| Problem                                      | Solution                                                                                                    |
| -------------------------------------------- | ----------------------------------------------------------------------------------------------------------- |
| No project yet                               | `npx eve@latest init my-agent --non-interactive`; never write the scaffold by hand                          |
| Existing project, before any change          | Compare `node_modules/eve/package.json` with `npm view eve version`; say when behind, never upgrade unasked |
| About to write eve code                      | Read the one page `node_modules/eve/docs/README.md` maps to the task; the installed docs win                |
| The request names Slack, Linear or GitHub    | `eve registry search <name> --json`, then `eve add <item> --non-interactive`                                |
| `defineDynamic` is slow or hits a rate limit | It runs before every model call; put each read in `ctx.memo(key, fn)`                                       |
| "Returned an unbranded value"                | A `define*()` built inside a memo; memoize the data, build the definition outside                           |
| The API was called twice                     | Send an idempotency key built from the operation, never from `ctx.callId` alone                             |
| A tool charges, sends or deletes             | `approval: always()`, or a policy whose last line returns `"user-approval"`                                 |
| One yes should not cover every amount        | Not `once()`; use `always()` or a policy that reads the input                                               |
| A connection tool ran without a card         | `toolName` is `<connection>__<tool>`; match with `endsWith("__name")`                                       |
| A remote MCP server                          | `tools.allow`, not `tools.block`, and an `approval` policy                                                  |
| 401 on every request after deploy            | Delete `placeholderAuth()`; your authenticator first, `localDev()` last                                     |
| Before deploying                             | `eve-check.mjs . --gate --ship`; it fails on `placeholderAuth()` and on `auth: [localDev()]`                |
| `eve dev` hangs in an agent session          | `npm exec -- eve dev --no-ui --port 2317`; wait for `[DEV] ready at`                                        |
| Stopping the dev server                      | By the PID listening on the port, never by process name                                                     |
| Is the turn finished                         | `turn.settled` with `outcome: "completed"` in the stream                                                    |
| `MODEL_CALL_FAILED`, no credentials          | Inconclusive for the model, never a pass; `npm exec -- eve link`                                            |
| `eve build` passed, types are wrong          | `eve build` does not type-check; run `npm run typecheck`                                                    |
| An eval that only calls `t.succeeded()`      | Add `t.calledTool(...)` and `t.check(turn.reply, includes(...))`                                            |
| `matches(/x/)` fails the typecheck           | `matches()` takes a schema; `includes()` takes a RegExp                                                     |
| A judge that never fails                     | `t.judge("...").atLeast(0.8)`                                                                               |
| The schedule never fires locally             | `POST /eve/v1/dev/schedules/<name>`                                                                         |
| `409 session_stranded`                       | An eve upgrade off Vercel Workflow stranded open sessions                                                   |
| `principal_required`                         | A per-user connection ran with no signed-in person                                                          |
| `HostSandbox` on Windows                     | It needs Linux or macOS; use Docker, just-bash or WSL2                                                      |
| Sessions start and then stall behind a proxy | Forward `/.well-known/workflow/` as well as `/eve/`                                                         |
| Is it safe to deploy                         | The ten checks in `shipping`; a row with no evidence is a no                                                |
