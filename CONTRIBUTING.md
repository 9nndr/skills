# Working on this library

Everything needed to continue this catalogue lives in the repo. If you are picking this up cold, read this file, then `catalog.tsv`, then `sources.tsv`.

## The files

| File | What it is |
| --- | --- |
| `catalog.tsv` | The source of truth. One row per entry: `area`, `mode`, `key`, `source`, `lic`, `size`, `what`, `when`, `why`. |
| `sources.tsv` | Provenance. One row per repo ever added: `area`, `repo`, `vendored` or `link-only`, `licence`, pinned commit. |
| `INDEX.md` | Generated. Never edit by hand; run `python3 build-index.py`. |
| `LOCAL-CHANGES.md` | Generated. Lists every file whose example credential was replaced. Run `python3 tools/update-local-changes.py`. |
| `build-index.py` | Renders INDEX.md from catalog.tsv. Area titles, section notes and the "pick by task" table live at the top of this script. |
| `sync.sh` | Re-pulls every vendored row at its latest commit. |
| `tools/add-candidate.py` | Verifies a candidate repo (licence, size, last push, contents), copies it and records it in sources.tsv. |
| `tools/update-local-changes.py` | Redacts credential-shaped strings and rewrites LOCAL-CHANGES.md. |

`catalog.tsv` plus `sources.tsv` is enough to rebuild everything except the copied files themselves, which `sync.sh` fetches from the pinned repos.

## Adding an entry

1. Find a candidate repo. Prefer actively maintained, real skill packs or real collections: a repo of `SKILL.md` files, a curated list, or a directory of specs. Not a framework, not a dead repo, not a duplicate of a table already here.
2. Verify it: repo resolves, licence, size, last push date, and what it actually contains (count `SKILL.md`, look at the skill names). `tools/add-candidate.py` does this.
3. Decide `mode`:
   - `vendored` when the licence allows redistribution (MIT, Apache-2.0, CC0-1.0, BSD-2/3, ISC, Unlicense), the repo is 40 MB or smaller, and it is a pack or a list rather than a running service.
   - `link-only` otherwise, with a short `why`: no licence file, copyleft, too large, or it is a server you install from its own repo.
4. Clone it into the area folder with the script; it prunes files over 2 MB and drops `.git`.
5. Add the `catalog.tsv` row with a real `what` (name the skills, count them) and a `when` that answers "what am I about to do that needs this".
6. Run `python3 tools/update-local-changes.py`, then `python3 build-index.py`.
7. Commit and push a group of related entries together, and say which areas the group covers in the message.

## Rules that do not change

- No copies of unlicensed, GPL or AGPL material. Link it and say why in the `why` column.
- No dead repos: anything last pushed before mid-2025 stays out, however popular.
- No duplicate tables. A second list is only worth a row if it curates differently.
- Every row needs a licence and a size. "Unknown" is not an entry.
- Never edit a copied file except through `tools/update-local-changes.py`. That script exists because GitHub refuses pushes containing credential-shaped strings; it replaces the literal with a placeholder and records the file.
- Keep `INDEX.md` generated. If a table needs a new column, change `build-index.py` and rebuild.

## Areas

`general`, `android`, `ios`, `flutter`, `web`, `languages`, `backend`, `databases`, `design`, `testing`, `release-ci`, `apis`, `mcp`, `data-ml`, `security`, `gamedev`, `desktop`. New areas are added by extending the `AREAS` list in `build-index.py` and using the same key in `catalog.tsv`.

## Where to look next

The library is deep on Android, Kotlin, Compose, iOS and Swift, Flutter, web and motion, security and reverse engineering, release and store submission, and general engineering workflows. It is thin on:

- observability and incident work (only a handful of packs), and SRE practice in general
- payments beyond Paymob, Descope auth and the app-paywall skill
- maps and geolocation (one MCP server), and location-based app work
- email and messaging infrastructure (sending, deliverability, templating)
- Compose Multiplatform and Kotlin Multiplatform beyond a few packs
- Rust and Go web frameworks, and data engineering beyond Spark
- desktop frameworks (Tauri, Electron) and hardware or IoT work

When adding entries, check a candidate before it goes in: the licence, the size, the last push date and what it actually contains. `tools/add-candidate.py` does those checks and makes the copy. `tools/update-local-changes.py` must run before every commit, because GitHub refuses pushes containing credential-shaped strings; it replaces the literal and records the file. `build-index.py` regenerates INDEX.md. A quality line applies: skip thin single-skill repos with no traction, skip duplicate aggregator dumps, but keep substantial packs even when stars are low if the author is credible.
