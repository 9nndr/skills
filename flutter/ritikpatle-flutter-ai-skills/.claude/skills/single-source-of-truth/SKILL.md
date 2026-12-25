---
name: single-source-of-truth
description: Keeping one owner for every fact in the app — state, data, configuration, constants, strings, theme, generated files and docs — so a change is made once and everything else reads or derives from it; and, where several copies are genuinely needed (cache vs server, offline copies, native config, mirrored tool files), deciding which one wins and keeping the others in sync. Use when adding state, data, a constant, a config value or a mirrored file, when the same value lives in two places, or when screens show different values for the same thing.
---

# Single source of truth

## Look first

Find where the app keeps each kind of fact today: app-wide Cubits, repositories and caches,
constants files (endpoints, route names, preference keys, remote config keys and defaults, asset
paths), the theme, ARB files, generated files, and project docs. Search for values that appear in
two places (the same string, URL, key or number) before adding a new one.

## The rule

Every fact has **one owner**. Everything else **reads** it from the owner or **derives** it — it
never keeps its own copy that has to be updated by hand. Apply it wherever it fits; where a second
source is genuinely needed, follow "When there must be more than one" below instead of forcing it.

## Where it applies in an app

| Fact | Owner | Not |
|---|---|---|
| App-wide state (locale, theme, session, connectivity) | one app-wide Cubit/service | a copy in each screen's state |
| A screen's state | its ViewModel | values cached in widgets |
| Values that can be computed (counts, "is empty", totals, flags) | derived from the owner's state | stored separately and updated alongside |
| Data from the backend | its repository (and the cache behind it) | each screen fetching and keeping its own copy |
| Something changed in one screen and shown in others (saved, liked, read) | one store with a stream the screens listen to | each screen's own set, refreshed by hand |
| Endpoints, route names, preference keys, remote config keys + defaults, asset paths, durations | one constants file each | literals scattered through features |
| Colours and text styles | the theme | hardcoded values |
| User-facing text | ARB files | string literals |
| A concept's shape | one entity; DTO → entity mapping in one place | parallel models for the same thing |
| A business rule or validation | one use case or one validator | re-implemented in the widget and the ViewModel |
| Generated code and files (l10n, DI config, serializers, editor rules) | the source they're generated from | hand edits to the generated output |
| The API contract | the API documentation | assumptions spread through data sources |

## When there must be more than one

Some duplication is real and right: a local cache of server data, an offline copy, native config
that each platform needs in its own file, a backend enum mirrored in the app, a rules file copied
for another tool. Then:

1. **Name the primary.** Decide which copy wins on conflict and write it down where the copies
   live (e.g. "server is the truth; the cache is replaced on every successful fetch", or
   "offline-first: the local database is the truth; sync pushes and pulls").
2. **Mark the copies.** A short note at the top: "generated from …" or "mirror of …".
3. **Sync them regularly**, never "when someone remembers": a generator or script where possible,
   otherwise the same change updates every copy, and the review checklist asks for it.
4. **Check they match**: a test or script that fails when they drift (e.g. every remote config key
   has a built-in default; every enum value from the API is handled; a generated file is
   up to date).
5. **Expire stale copies**: caches carry a timestamp or version and are refreshed or dropped.

## Don't force it

- Two features whose models only *look* alike today may change for different reasons; give each
  its own model rather than coupling them through a shared one (see `modular-architecture`).
  Share only what is truly the same fact.
- Don't build a central store for state only one screen uses; the screen's ViewModel is its owner.
- A value used once doesn't need a constants file; the second use does.

## Review checklist

- Is any new value already defined somewhere? Read it from there.
- Is any new state a copy of state that already has an owner? Derive or listen instead.
- Does a change to this fact need edits in more than one place? Then either make one the owner or
  add the sync step and the check.
- Were generated files regenerated rather than edited?

---

Author: Ritik Patle · Copyright © 2026 Ritik Patle · Free to use under the [MIT License](../../../LICENSE).
