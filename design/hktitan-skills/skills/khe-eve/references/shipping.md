---
title: shipping
summary: The pre-production pass for an eve agent: the ten checks with the evidence each needs, the deploy commands, what changes off Vercel, and the Windows and sandbox limits.
---

# Shipping

`ship` answers one question: is this agent safe to put in front of people. It ends in a yes or a no per row, each with what you looked at. It deploys only when the user asked for a deploy in this session. Pages: `guides/deployment/index.md`, `guides/deployment/vercel.mdx`, `guides/deployment/self-hosting/index.md`, `guides/deployment/workflow-worlds.md`, `sandbox/index.mdx`, `responsible-use.md`.

## The ten checks

| # | Check | Evidence |
|---|---|---|
| 1 | The [verifying](verifying.md) loop passed, steps 1 to 6, with the gate run as `--gate --ship` | The gate's last line (`eve-check passed` under `--ship`), the typecheck and build exit codes, the settled turn, the eval exit code |
| 2 | Route auth is real | `agent/channels/eve.ts` holds no `placeholderAuth()` and is not `localDev()` alone (`--ship` fails both), an authenticator of the product's own comes first, and `none()` is absent or the user chose it for a public demo |
| 3 | Every custom channel route authenticates | Each `defineChannel` route verifies its caller before `send`; each `auth: null` has a reason the user accepted |
| 4 | Every side-effecting tool is gated and keyed | For each tool that writes outside the process: its `approval`, and its idempotency key or check-before-act. List them |
| 5 | Every connection is narrowed | `tools.allow` (or `operations.allow`), and an `approval` policy that matches qualified names and ends in `"user-approval"` |
| 6 | Built-in tools were reviewed | For `bash`, `write_file`, `edit_file`, `web_fetch`, `web_search`: kept, wrapped or disabled, with the reason |
| 7 | The sandbox has a provider and an egress policy | The provider the build records, and `networkPolicy` set on purpose |
| 8 | Secrets live in the host's environment | Every `process.env.X` the code reads is set on the host; none is in source, instructions or skills |
| 9 | The model credential exists in production | Project OIDC on Vercel, else `AI_GATEWAY_API_KEY` or a provider key |
| 10 | The deployed agent answered | `curl https://<host>/eve/v1/health`, then one real turn: `npm exec -- eve remote connect --url https://<host> --print "<prompt>"`, which exits non-zero when the turn fails, is cancelled or needs input |

A row with no evidence is a no. Check 10 is the only proof that the deployment works; a green build is not.

## Deploying to Vercel

```bash
npm exec -- eve link --non-interactive --project <name-or-id> [--team <id-or-slug>]
npm run typecheck && npm exec -- eve build
npm exec -- eve deploy --non-interactive --yes
```

`--yes` confirms a production deploy, so it is never passed unless the user asked for production. General Vercel mechanics (domains, environments, rollbacks) belong to `deploy-to-vercel` (Vercel).

## Off Vercel

- `eve build`, then `eve start`. The output is a Node server in `.output/`.
- The reverse proxy forwards both `/eve/` and `/.well-known/workflow/` without rewriting paths. With only `/eve/` forwarded, sessions start and then stall.
- `vercelOidc()` does not belong in the auth walk. Use `jwtHmac()`, `jwtEcdsa()`, `oidc()`, `httpBasic()` or a custom `AuthFn`.
- The workflow world needs persistent storage. The local world serves one process; replicas need the Postgres world.
- Schedules run on one replica: `eve start --no-schedules` on the others.
- A production build never falls back to the just-bash sandbox. With no Docker daemon at build time and no provider in `agent/sandbox.ts`, the build succeeds and the first session that opens the sandbox fails. Select the provider in the file.
- An eve upgrade strands every open session (`409 session_stranded`): a self-hosted world serves one eve version at a time. Upgrade only with the user's go-ahead; see [staying-current](staying-current.md).

## Windows

- `eve dev` needs a TTY; agents use `--no-ui` as in [verifying](verifying.md).
- `HostSandbox` needs Linux or macOS. On Windows use Docker, the just-bash sandbox, or WSL2.
- With no Docker daemon running, `eve dev` and `eve eval` use the just-bash sandbox, which runs no native processes and isolates no network. A tool that passes there has not been tested in the sandbox production will use.
- Seen on eve 1.7.0: with a `package.json` in a parent folder whose `packageManager` names yarn, `npx eve@latest init` ran yarn, the install failed and `init` removed the project. Scaffold outside that tree.

## Bundle

Everything under `agent/` and its imports ships in the function and runs at instance start. Import an SDK inside the function that uses it (`await import("stripe")`), keep one version of each dependency, and create no client at module scope. Measure with `npm exec -- eve build --profile .eve/build-profiles/baseline.json`.
