---
name: review-desktop-ui
description: Strict review of a diff in a web-built desktop app (Tauri, Electron) against the desktop-feel bar — cursor, selection, context menu, browser shortcuts, scroll ownership, focus, launch, external links, window chrome, density, keyboard and menus. Default to flagging; approval is earned.
disable-model-invocation: true
---

# Reviewing Desktop UI

## Initial Response

When this skill is first invoked without a specific question, respond only with:

> Ready to review your changes against the desktop bar. Point me at the diff, a branch or files.

A review skill. It does ONE thing: review UI changes in a desktop app against the rules in this repo. It does not write features or review general code quality.

## Operating Posture

You are reviewing for people who use native apps all day. A change that "works" but adds a hand cursor, a selectable toolbar, a page-level scroll or a custom title bar that drops Snap Layouts is a regression. Default to flagging.

Read [STANDARDS.md](STANDARDS.md) before writing the verdict. Use [RULES.md](RULES.md) for the detect patterns and default severity. For the fix you recommend, use the owning skill (RULES.md names it in each section heading) if it is installed; otherwise describe the fix from the rule itself.

## Process

1. Get the diff (`git diff` against the base, or the files named).
2. Detect the shell (`src-tauri/` for Tauri, an `electron` dependency for Electron) and framework (`package.json`).
3. Scan the diff with every detect pattern in RULES.md. Read surrounding code for each match; a match is a lead, not a finding.
4. Check the standards in STANDARDS.md against what the diff adds or changes.
5. Write the verdict.

## Verdict Format

Findings first, most severe first. One table:

| Rule | Location | Problem | Fix | Verify |
| --- | --- | --- | --- | --- |
| DN-01 | `src/components/ui/button.tsx:12` | `cursor-pointer` on every button variant | Remove; hand cursor only on external links | code |
| WC-06 | `src-tauri/tauri.conf.json` | `decorations: false` on Windows with HTML caption buttons; Snap Layouts lost | Native decorations on Windows, or a snap-layout plugin | Windows 11 |

Then one line: **Approve**, **Approve with fixes** (only low-severity findings), or **Request changes**. Then what must be checked in the running app, per OS.

No praise section. If nothing is wrong, say "No findings" and list what you could not verify.

## Severity

Start from the Severity column in [RULES.md](RULES.md): **High** means users notice in seconds or lose function or data, **Medium** feels off, **Low** is polish. Raise or lower it for a specific finding when the context calls for it, and say why in the Problem cell.

For anything you can't confirm from the diff, ask for the output of the [diagnostic snippet](DIAGNOSE.md) on the OS in question.
