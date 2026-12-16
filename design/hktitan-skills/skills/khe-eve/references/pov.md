---
title: pov
summary: Your opinions and taste calls for this skill. They override its defaults.
tags: [pov, opinion, customizable]
---

# Point of view

This file is **meant to be edited by you**. The rest of the skill is canonical; this is your override layer. Read it before any job, alongside [gotchas](gotchas.md).

## How to use this file

Add calls that override or extend the defaults. Two kinds are useful:

1. **Hard overrides**: "Every agent here deploys to Vercel; skip the Off Vercel section." or "The package manager is pnpm: use `pnpm exec eve`, never `npm exec -- eve`."
2. **Taste calls**: "A tool that moves money always takes `always()`, never `once()` or `auto()`."

Be specific. "Keep it safe" gives the agent nothing.

Three things this file can never override:

- A side-effecting tool ships with a gate and a key (Hard rules 2 and 3).
- Done means a real turn ran, and a missing model credential is reported as inconclusive (Hard rule 5).
- eve is never upgraded, and nothing is deployed, unless you asked in this session (Hard rule 6).

## Your POV

> Examples to fill in:
>
> - The package manager is ____.
> - New agents use the model ____ and deploy to ____.
> - The port for a verification dev server is ____ (default here: 2317).
> - Money, email and deletion always take ____ approval.
> - The judge threshold for a tone check is ____ (default here: 0.8).
> - I always want ____ (for example, an eval that replays the request that found the bug).
