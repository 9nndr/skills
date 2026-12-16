---
parent-skill: env-config
purpose: core
layer: 2
load-when: Agent needs the mental model and key abstractions
---
<!-- generated: do not edit — source: knowledge/atoms/devops/env-config/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Core guidance: 12-Factor PHP Configuration

## Cache resolved config in production to avoid per-request parsing

In production, compile the resolved configuration into a single cached file at
deploy time instead of reading and parsing env/`.env` on every request.

**Why:** Parsing dotenv and merging config per request adds measurable latency; a
build-time config cache turns it into a one-off cost paid at deploy.

## Commit .env.example, never the real .env

Commit a `.env.example` documenting every required key with placeholder values,
add `.env` to `.gitignore`, and keep real values out of version control.

**Why:** The example is living documentation of the config contract, while gitignoring
the real file prevents secrets from ever being committed.

## Resolve config once, not with getenv in hot paths

Read environment variables into a typed config object at boot and inject that,
rather than scattering `getenv()`/`$_ENV` lookups through the request path.

**Why:** Centralizing resolution keeps the config contract explicit, testable, and
cacheable, and avoids repeated lookups and stringly-typed access deep in code.

## Validate and cast env values at boot

At application boot, read each required variable once, cast it to the correct
type, and fail fast with a clear error if a required value is missing.

**Why:** Env vars are always strings and may be absent; validating at boot turns a
silent misconfiguration into an immediate, obvious startup failure.
