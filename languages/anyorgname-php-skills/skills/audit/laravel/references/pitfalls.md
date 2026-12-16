---
parent-skill: laravel
purpose: pitfalls
layer: 2
load-when: Agent hits a subtle bug or unexpected behavior
---
<!-- generated: do not edit — source: knowledge/atoms/audit/laravel/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Pitfalls: Audit — Laravel Smells

## Flagging .env.example placeholders as leaks

Treating every value in `.env.example` or a dummy `.env` as a leaked secret floods the
report with false positives; placeholders like `APP_KEY=` or `DB_PASSWORD=secret` are
templates, not credentials.

**Why:** The template file is meant to be committed; only real values that grant access are actual leaks.

**Fix:** Confirm the file is a real committed `.env` (not `.env.example`) and that the value is a
working credential before raising a secret-leak finding.

## Flagging idiomatic facade use as abuse

Reporting every facade call as abuse misfires — facades in thin controllers, routes,
console commands, and Blade views are idiomatic Laravel and do not hurt testability.

**Why:** Facade abuse is about global state leaking into domain logic, not the framework's intended HTTP and CLI glue.

**Fix:** Scope facade-abuse findings to domain and service classes where injection would improve
testability; leave idiomatic glue-layer usage alone or note it at low severity.

## Reporting local sync queue as a prod issue

Seeing `QUEUE_CONNECTION=sync` in a local `.env` and raising a critical production finding
is wrong when production actually runs redis; the local default is fine for development.

**Why:** The finding measures production risk, so the deployed config is what matters, not a developer's machine.

**Fix:** Verify the production environment or deployment config before flagging sync-in-prod; if
production uses a real driver, drop the finding or downgrade it to an informational note.
