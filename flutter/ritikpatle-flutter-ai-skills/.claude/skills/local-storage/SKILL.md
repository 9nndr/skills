---
name: local-storage
description: Storing data on the device — shared_preferences behind one preferences wrapper for small settings and flags, sqflite + path for lists and cached responses, schema upgrades, caching rules, and values that native code also reads. Use when saving a setting, flag, saved item or cached response, adding a table, or renaming a preference key.
---

# Local storage (shared_preferences, sqflite, path)

## Look first

Find the preferences wrapper and its key constants, and where the database is opened (usually the
DI module). Reuse them.

## SharedPreferences — small settings and flags

- Only through one wrapper class with typed getters/setters; keys as constants.
- Typical contents: theme mode, language, device id, "has seen tour/onboarding", chosen icon.
- **Check native code before renaming a key:** Android reads Flutter preferences as
  `FlutterSharedPreferences` with a `flutter.` prefix (e.g. a splash screen following the saved
  theme). Search `android/` and `ios/` for the key first.
- Never store tokens, passwords or personal data here.

## SQLite (sqflite + path) — lists and caches

- Open one database in the DI module (`getDatabasesPath()` + `join`), create tables there.
- A small key → JSON cache table with a timestamp covers most response caching
  (`get(key, maxAge:)`, `put`, `remove`, `clear`).
- Feature data sources wrap the database; repositories never write SQL.
- Schema change: bump the version and add an `onUpgrade` step (`if (oldVersion < n) …`); never
  drop a table with user data.

## Caching rules

- Show cached data first when it exists, refresh in the background, keep the cache if the refresh
  fails.
- Every cache has a maximum age and one owning data source.
- Network images are cached by the image package, not by you.

---

Author: Ritik Patle · Copyright © 2026 Ritik Patle · Free to use under the [MIT License](../../../LICENSE).
