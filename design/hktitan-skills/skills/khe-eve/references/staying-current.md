---
title: staying-current
summary: The version and docs rule: read the installed version first, compare with npm, read the bundled page before writing, never upgrade unasked, and what to do when the docs and this skill disagree.
---

# Staying current

eve moves fast: its 1.0 renamed session events, assertions and config fields, and code written from memory uses the old names. This skill holds judgment. The exact API lives in the docs that ship with the installed version, and those win.

## First step in an existing project

```bash
node -p "require('./node_modules/eve/package.json').version"
npm view eve version
```

1. Not installed: run the project's install, then read the version.
2. Installed equals latest: say so in one line and go on.
3. Installed is behind: say both versions and that `node_modules/eve/docs/guides/upgrade/` holds the guides. Go on with the installed version.
4. `npm view` did not answer: say the comparison is inconclusive. Never guess a latest version.

The gate prints the same three facts as its `eve-version:` line.

**Never upgrade eve unasked.** On every workflow world except Vercel Workflow, only the eve version that started a session can resume it, so an upgrade strands each open session with `409 session_stranded`. An upgrade is the user's decision, made with the count of open sessions in front of them.

When the user asks for the upgrade: read `guides/upgrade/index.md` in the new version's docs, run the gate (its `stale-api` line names each removed name and its replacement), run the whole loop in [verifying](verifying.md), and upgrade callers before the remote agents they call.

## Before writing eve code

1. Open `node_modules/eve/docs/README.md`. Its table maps the task to one page.
2. Read that page. Stop reading when the file location, the imports and the definition's shape are clear.
3. Take every import path, option name, route and number from that page, never from memory and never from this skill's examples when the two differ.

Do not glob `node_modules` or read the docs tree end to end: one page per task.

For something newer than the installed version, `https://eve.dev/docs` and its `llms.txt` follow the `main` branch, which can hold changes no release has shipped. For an installed project the bundled docs win over the site.

## A new project is always the latest

```bash
npx eve@latest init my-agent --non-interactive
```

`@latest` makes the scaffold, its `AGENTS.md` and its bundled docs match one version. Never copy a scaffold from another project or from memory.

## When the docs and this skill disagree

The docs win. Do what the installed page says, and append one line to [gotchas](gotchas.md) with the date, the installed version, what this skill said and what the page says. The skill was written against the version recorded in [sources](sources.md); the gate reads that line and says when the project runs a different one.

## Names that are gone

The gate's `stale-api` line fails on these. Each has a page in `guides/upgrade/`.

| Gone | Now |
|---|---|
| `compaction: { thresholdPercent }` | `compaction: { threshold }` |
| `credentialOwner` on connection auth | `principalType: "app" \| "user"` |
| `agentWithModel` | `agent({ models })` from `eve/tools/agent` |
| `approvalKey` | An `approval` policy; `once()` |
| `defineDurableCallback`, `defineDurableSchema` | An ordinary function and an ordinary schema; `ctx.memo` inside `defineDynamic` for a read that must stay fixed |
| `import ... from "workflow"` | `eve/workflow`, `eve/workflow/api` |
| `loadedSkill`, `calledSubagent`, `noFailedActions`, `parked()` | `calledSkill`, `calledAgent`, `noFailedCalls`, `awaitingInput()` |
| `requireInputRequest`, `inputResponses` | `requireInteraction`, `answers` |
| `message.completed`, `action.result`, `turn.completed` | `content.completed`, `call.settled`, `turn.settled` |
| `eve remote invoke` | `eve remote connect --print <prompt>` |

A script that still listens for an old event name does not error. It waits for an event that never comes.
