---
title: deciding
summary: The walks that pick what to build: scaffold or not, registry before code, which slot a behaviour belongs in, static or dynamic, where data lives, and how a call runs.
---

# Deciding

Every walk is ordered. Take the first yes and stop. Each row names the bundled page to read before writing the code; paths are under `node_modules/eve/docs/`, and its `README.md` maps every other task to a page.

## Start a project

| Ask | Do |
|---|---|
| No project yet? | `npx eve@latest init my-agent --non-interactive`. The target is a new or empty folder: `init` refuses a folder that holds files and no `package.json`. |
| A package with no `agent/` folder? | `npx eve@latest init . --non-interactive` from that package. It adds `agent/` and the missing `eve`, `ai` and `zod` dependencies. |
| Several agents that are addressed separately? | `npx eve@latest init <name> --agents support,research --non-interactive` |
| Already an eve project? | Do not run `init`. Go to [staying-current](staying-current.md). |

Keep `--non-interactive` in the command. The CLI reference says it scaffolds and installs, then returns without starting development, and that coding-agent invocations return either way; the flag makes the scaffold-only behaviour explicit and independent of agent detection. Never write `package.json`, `tsconfig.json` or the first `agent/` files by hand: the scaffold pins the Node version, the import map, the `typecheck` script and the project's `AGENTS.md`, and a hand-written one drifts from the installed version on the first line. After `init`, read the project's `AGENTS.md`. Page: `getting-started.mdx`, `reference/cli/index.md`.

## Registry before code

When the request names a product or a service (Slack, Linear, GitHub, Sentry, a memory store), search before writing:

```bash
npm exec -- eve registry search <name> --json
npm exec -- eve registry view <item>
npm exec -- eve add <item> --non-interactive
```

1. An official item whose `implementation` is `native` exists: install it. Stop.
2. Only a Chat SDK adapter exists: install that. Stop.
3. Nothing fits, or the capability is generic (a calculation, your own database): author it.

`eve add --non-interactive` exits 0 when setup finished, 1 when it failed, 2 when it needs an answer or a prerequisite: on 2, run the `next.command` from its last event. Never pass a secret in `--answer`; secrets go in `.env.local` and the host's environment. An integration writes files and adds dependencies, so read the diff before running the agent. The shipped channel verifies signatures, maps threads to sessions and renders approval cards; a hand-written webhook does none of that until someone writes it. Page: `install-integrations.mdx`.

## Which slot

| The behaviour | Slot | Page |
|---|---|---|
| Identity, tone, standing rules needed on every turn | `agent/instructions.md`, kept short | `instructions.mdx` |
| A procedure the model needs only for some tasks | A skill in `agent/skills/`. A skill adds instructions, never tools | `skills.mdx` |
| An action your code performs | A tool in `agent/tools/<name>.ts`; the file name is the name the model sees | `tools/index.mdx` |
| An action a remote MCP server or an OpenAPI service performs | A connection in `agent/connections/` | `connections/index.mdx` |
| A fixed order of steps, or a wait for a person, a webhook or a timer | A workflow tool (`defineWorkflowTool`) | `tools/workflows.mdx` |
| A specialist with its own prompt, tools or sandbox | A subagent in `agent/subagents/<name>/`. It inherits none of the parent's tools, skills or connections | `subagents/index.mdx` |
| Recurring work with nobody present | A schedule in `agent/schedules/` | `schedules.mdx` |
| A fact that must outlive the session | Memory | `memory/index.mdx` |
| A fact your agent owns for one session | `defineState` | `concepts/state.md` |
| Files, datasets, command output | The sandbox workspace, never the prompt | `sandbox/index.mdx` |
| A way for people or systems to reach the agent | A channel: the registry first, then `defineChannel` | `channels/index.mdx` |
| Watching events, ending or continuing a turn | A hook. A hook cannot add text to the model's context; dynamic instructions do that | `guides/hooks.md` |

An ordering the product depends on ("publish only after review") goes in one workflow tool, never in the instructions: an instruction holds only as long as the model follows it.

## Static or dynamic

1. The same for every caller: a static file. Stop.
2. It differs by caller, tenant, channel or outside data: `defineDynamic((ctx) => definition | null)`.
3. It reads anything outside the process: every read goes inside `ctx.memo(key, fn)`. See [durability](durability.md).

Returning `null` hides a capability; it authorizes nothing. A check that must stop a caller sits inside `execute`. Page: `guides/dynamic-capabilities/index.md`.

## How a tool call runs

| The call | Use |
|---|---|
| Finishes in one step | `defineTool` |
| The turn waits for it, and it waits on a person, a timer or a webhook | `defineWorkflowTool` with `execute` |
| The conversation carries on while it works | `defineWorkflowTool` with `task` |
| The model sends it more input while it runs | `defineWorkflowTool` with `serve` |

A workflow tool defines exactly one of `execute`, `task` and `serve`. Page: `tools/tasks.md`.

## Whose credential a connection uses

| The service acts as | Auth |
|---|---|
| The agent itself, one shared key | `auth: { principalType: "app", getToken }`, and `getToken` returns `{ token }`, never the bare string |
| The signed-in person | `connect("<connector-uid>")` from `@vercel/connect/eve`, which needs route auth that yields `principalType: "user"` |

A per-user connection called from a schedule, or from a `localDev()` caller, fails with `principal_required`: no person exists to bind the grant to. Page: `connections/index.mdx`.
