---
parent-skill: cqrs
purpose: pitfalls
layer: 2
load-when: Agent hits a subtle bug or unexpected behavior
---
<!-- generated: do not edit — source: knowledge/atoms/architecture/cqrs/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Pitfalls: CQRS (Command Query Responsibility Segregation)

## A command handler that returns the read result

Returning the full updated entity from a command handler so the caller can render it merges the
write and read responsibilities the split was meant to keep apart.

**Why:** Once the command doubles as a query, the read path leaks into the write path and the model
drifts back to serving both, undoing CQRS.

**Fix:** Return at most a new identifier from the command, then issue a separate query to fetch the
read model for display.

## Surprising staleness from an async read model

Updating the read model asynchronously and then reading it immediately after a command can
show stale data, confusing users who expect their change to appear at once.

**Why:** An eventually consistent read side lags the write side, so a naive read-after-write returns the
pre-command state and looks like a bug.

**Fix:** Keep the read model synchronous until you truly need async, and where it is async, signal the
pending state in the UI or read from the write side for the just-changed record.

## Applying CQRS to every corner of the app

Forcing commands, queries, handlers, and read models onto simple lookups and settings screens
buries trivial features under ceremony.

**Why:** CQRS pays off where read and write needs genuinely diverge; applied uniformly it multiplies
classes and indirection for features that never needed it.

**Fix:** Apply CQRS to the bounded contexts with real read/write asymmetry, and let simple areas keep a
plain shared model.
