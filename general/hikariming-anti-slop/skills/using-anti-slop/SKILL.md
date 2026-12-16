---
name: using-anti-slop
description: Use at the start of any session that will write, edit, or review code - says which anti-slop skill to load before touching a file
---

# Using anti-slop

Slop is code that works and still makes the codebase worse: wrappers nobody needed, names that say nothing, types that were switched off, errors that were swallowed, comments that narrate, tests that cannot fail. It is the default output of a model that optimises for looking thorough. These skills replace that default.

## Which skill to load

Load the skill before you write the first line, not after the diff exists.

| You are about to | Load |
|---|---|
| Write or edit code in any language | `anti-slop:writing-clean-code` |
| Review a diff, a branch, or a pull request | `anti-slop:reviewing-for-slop` |
| Clean up code that already exists | `anti-slop:removing-slop` |

Then add the skill for the language of the file you are touching:

| Files | Load |
|---|---|
| `.ts`, `.tsx` | `anti-slop:clean-typescript` |
| JavaScript or TypeScript running on Node.js | `anti-slop:clean-nodejs` |
| `.java` | `anti-slop:clean-java` |
| `.go` | `anti-slop:clean-go` |
| `.py` | `anti-slop:clean-python` |
| `.rs` | `anti-slop:clean-rust` |
| `.kt`, `.kts` | `anti-slop:clean-kotlin` |
| `.cs` | `anti-slop:clean-csharp` |

A TypeScript service on Node.js takes both `clean-typescript` and `clean-nodejs`. A language with no skill here takes `writing-clean-code` alone.

## Order of authority

1. What the user asked for in this conversation.
2. The repository's own conventions: its linter and formatter configuration, its contributor guide, and the code around the change.
3. These skills.

When the repository already does something differently from a rule here, match the repository and leave the rule out. Do not open a style war inside someone else's diff.

## What does not change

The skills change how the code is written, not what you were asked to build. Do not widen the task to fix slop you happen to see nearby. Mention it in your report and leave it alone unless the user asks.
