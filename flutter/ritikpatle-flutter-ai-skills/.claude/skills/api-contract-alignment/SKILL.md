---
name: api-contract-alignment
description: Keeping the app and the backend in step — reading the real API responses before modelling them, "existing data wins" (adapt to the data that already exists), lenient DTOs that accept field aliases and unknown enum values, mock data that matches the real shape, and how to write a clear change request for the backend team. Use when adding or changing an endpoint, DTO or field, or when app and backend disagree about data.
---

# API contract alignment

## Look first

Find the endpoint constants, one existing DTO with its `fromJson`/`toEntity`, and its mock data
source. Get a **real** response (or the backend's sample) for the endpoint you're touching.

## Rules

- **Existing data wins.** If the database or an older app already has a field, adapt the app to
  it; ask the backend only for *additions*, never renames of what already works.
- **Lenient DTOs:** every field nullable; accept the canonical key and known aliases
  (`image` / `image_url` / `thumbnail`); numbers that arrive as strings; unknown enum values fall
  back to a safe default instead of crashing.
- `toEntity()` applies all defaults in one place.
- **Unknown is not zero.** Counts and stats stay nullable through to the entity; the UI hides a
  null instead of showing 0. Negative or unreadable numbers become null.
- **No new endpoint when an existing one can carry it.** Extend it with query parameters (filters,
  `page`/`per_page`, `include=…` for an extra block in the same response) or optional body fields
  on an existing upsert. A new endpoint is for genuinely new data with its own lifecycle.
- **Pass what the page already knows into `toEntity()`** (e.g. the name a profile was opened with),
  so a sparse response still produces a usable entity.
- **Mock = real shape.** The mock data source returns JSON shaped exactly like the real API, so
  switching to real data doesn't change parsing.
- New endpoint: add the constant, a network and a mock data source, and a parsing test with a real
  sample — in the same change.

## When the backend must change

Don't hide it with an app workaround. Write a short request: endpoint, current response, needed
response, why, and whether the app can cope with both during the change. Keep these requests in
one list the backend team can work through.

---

Author: Ritik Patle · Copyright © 2026 Ritik Patle · Free to use under the [MIT License](../../../LICENSE).
