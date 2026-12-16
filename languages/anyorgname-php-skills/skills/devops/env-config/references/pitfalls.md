---
parent-skill: env-config
purpose: pitfalls
layer: 2
load-when: Agent hits a subtle bug or unexpected behavior
---
<!-- generated: do not edit — source: knowledge/atoms/devops/env-config/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Pitfalls: 12-Factor PHP Configuration

## Cached config ignores env changes until rebuilt

Frameworks that cache resolved config (e.g. `config:cache`) stop reading env vars at runtime, so later env changes have no effect.

**Why:** An operator updates an env var, restarts, and sees no change because the cached config file still holds the old values.

**Fix:** Rebuild the config cache as part of every deploy, and never call the env reader
directly in application code once config is cached.

## Committing .env leaks secrets into git history

Accidentally committing a real `.env` puts every secret it holds into git history, where deleting the file does not remove it.

**Why:** The secret persists in prior commits and any clone or fork, so it must be treated as compromised.

**Fix:** Add `.env` to `.gitignore` before the first commit; if one leaked, rotate the
exposed secrets immediately and scrub history with a tool like git-filter-repo.

## Env values are strings, so "false" is truthy

Every environment variable is a string, so `getenv('DEBUG')` returns the string `"false"`, which is truthy in a boolean check.

**Why:** A flag that reads `"false"` still enables the feature, a subtle and dangerous configuration bug.

**Fix:** Cast explicitly — compare against `'true'`, use `filter_var($v, FILTER_VALIDATE_BOOL)`,
or map through a typed config layer that coerces booleans and integers.
