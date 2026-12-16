---
parent-skill: scripts
purpose: pitfalls
layer: 2
load-when: Agent hits a subtle bug or unexpected behavior
---
<!-- generated: do not edit — source: knowledge/atoms/composer/scripts/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Pitfalls: Composer Scripts

## Script name collides with a Composer command

Naming a script after a built-in command like `install` or `update` silently overrides that command.

**Why:** Composer runs your script instead of the native command, so `composer install` may
no longer install dependencies and confuses everyone on the team.

**Fix:** Name scripts with task-specific verbs (`test`, `lint`, `check`) and never reuse a reserved Composer command name.

## Post-install hook fails under --no-dev

A `post-install-cmd` that calls a dev-only tool crashes when production runs `composer install --no-dev`.

**Why:** Under `--no-dev` the dev dependency is absent, so the hook invokes a missing binary
and the whole install exits non-zero, breaking the deploy.

**Fix:** Guard dev-only steps so they skip when the tool is missing, or move them to a dedicated dev-only script not bound to install.

## Chained shell command hides a failure

Joining sub-commands with a shell pipe or a stray `|| true` can make a failing step report success.

**Why:** If the aggregate script masks a non-zero exit code, CI goes green while tests or
linting actually failed, letting broken code merge.

**Fix:** List sub-commands as separate array entries so Composer stops on the first non-zero exit, and avoid `|| true` on quality gates.
