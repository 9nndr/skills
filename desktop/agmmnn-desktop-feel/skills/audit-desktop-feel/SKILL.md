---
name: audit-desktop-feel
description: Read-only audit of a whole web-built desktop app (Tauri, Electron) against every desktop-feel rule, written as prioritized, self-contained plans that another agent or a cheaper model can execute. Use when the user wants to know why the app "feels like a website" across the board, wants a survey before a polish pass, or wants work they can hand off.
disable-model-invocation: true
---

# Auditing Desktop Feel

## Initial Response

When this skill is first invoked without a specific question, respond only with:

> Ready to audit the app. I'll read the codebase, change nothing, and write plans you can hand off.

**Read-only.** This skill never edits app code. Its output is plan files.

## Process

Follow [AUDIT.md](AUDIT.md) step by step. In short:

1. Detect shell, framework, OS targets (Tauri bundle targets, or electron-builder / Electron Forge targets) and component library.
2. Run every detect pattern from [RULES.md](RULES.md) across the codebase. Confirm each match by reading the code. A real problem that no rule covers is still a finding: write it up under the closest rule and flag it as "no matching rule" in the index.
3. Group confirmed findings into plans: one plan per area that one agent can finish in one sitting (for example "shell CSS", "window frame on Windows", "density tokens"), at most about 5 rules each. See [AUDIT.md](AUDIT.md#4-group-into-plans) for splitting and sizing.
4. **Decide the order before writing anything** (see Priority), so file numbers match it.
5. Write each plan with [PLAN-TEMPLATE.md](PLAN-TEMPLATE.md) to `desktop-feel-plans/NN-<slug>.md` in the project.
6. Write `desktop-feel-plans/README.md` with the index layout in [AUDIT.md](AUDIT.md#6-index).

## Priority

Order plans by severity first, then by reach. Never by area.

1. **Data loss** comes first whatever its area: unsaved work lost on close, quit or update (DI-03, DI-10), jobs killed without warning.
2. **High** severity, then **Medium**, then **Low**. A plan takes the highest severity among its findings.
3. Within a severity, plans that affect every screen or every launch come before ones that affect a single screen.
4. Then cheaper plans first.

Severity starts from the Severity column in RULES.md. Raise or lower it for a specific finding when the context calls for it, and write the reason in the plan (for example: "DN-06 is High by default, but here the browser menu is already gone; the problem is the missing text menu, so Medium").

## Output

Tell the user how many plans were written, list them in priority order, and name what you couldn't assess without running the app.
