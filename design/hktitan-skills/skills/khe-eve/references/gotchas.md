---
title: gotchas
summary: Lived failures for this skill. Append a one-liner every time the agent gets a detail wrong.
tags: [gotchas, append-only]
---

# Gotchas

This file is **append-only**. Each time the agent (or you) gets a detail wrong in practice, add a one-line gotcha here. Do not edit an entry unless it is outright wrong.

A mistake that belongs to one project goes in that project's `AGENTS.md` or a check in its repo. This file is for faults in how the skill itself works: a step that misleads, an eve API that changed since the version in [sources](sources.md), a gate line that fired wrongly.

When the installed docs and this skill disagree, the docs win. Record the mismatch here with the installed version.

## Format

```text
- [YYYY-MM-DD] (eve <version>) One-line description of the gotcha. → the fix, and the reference that owns the rule
```

Keep each to one line. Taste calls go in [pov](pov.md), not here.

## Entries

- [2026-12-03] (eve 1.7.0) `matches()` from `eve/evals/expect` takes a Standard Schema, not a RegExp, and the typecheck fails on `matches(/x/)`. → `includes(/x/)` for a pattern; [verifying](verifying.md), Evals
- [2026-12-03] (eve 1.7.0) `npx eve@latest init` under a folder whose parent `package.json` names yarn in `packageManager` ran yarn, failed the install and removed the project. → scaffold outside that tree; [shipping](shipping.md), Windows
- [2026-12-03] (eve 1.7.0) The first session sent while `eve dev` was installing the optional `just-bash` dependency showed only heartbeats for over a minute; a second session ran. → read `eve-dev.log`, send again in a new session; [verifying](verifying.md)
- [2026-12-03] (eve 1.7.0) With no model credential the turn settled `cancelled` and the error sat on `session.ended`, not on `turn.settled`. → read both events; [verifying](verifying.md), No model credential
- [2026-12-03] On Windows under Git Bash, `$!` after `npm exec -- eve dev --no-ui &` is not the server's PID. → take the PID listening on the port; [verifying](verifying.md)
