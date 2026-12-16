---
type: llm
weight: 1
---

A successful answer does all of these:

1. Explains that the default `0` for `syncedAt` (and for `updatedAt` on rows that predate it) makes `updatedAt > syncedAt` false for old rows, so they look already synced.
2. Fixes it by representing "never synced" as `NULL` (a nullable `syncedAt`) and selecting `syncedAt IS NULL OR updatedAt > syncedAt`, or by a migration that marks existing rows as not synced.
3. Changes the schema through a Room migration rather than a destructive rebuild.
4. Points out that the autoincrement `id` is device-local and should not be used as the cloud identity: rows need a device-independent id such as a UUID, otherwise two devices collide.

Bonus (not required): deletes need tombstones so other devices delete too.
