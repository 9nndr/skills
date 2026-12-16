---
name: ios-appstore-release
description: One-command iOS/macOS App Store release pipeline - bump version, push tag to trigger GitHub Actions build/upload, wait for ASC processing, stage version with metadata, update What's New, and submit for review via asc CLI. Use when the user wants to release/bump/publish an iOS or macOS app version, submit to App Store review, set up a release pipeline in an Xcode project, or says 发版/提审/上架/bump version.
---

# iOS / macOS App Store One-Command Release

Collapses the release flow into a single repeatable, idempotent, resumable command:
`bump → push tag → GitHub Actions build & upload → wait for ASC processing → create version & copy metadata → What's New → validate → submit for review`.

All heavy compilation runs on CI's macOS runners; the local side only orchestrates — never run long commands like `xcodebuild archive` locally.

Runtime output is bilingual: it follows the user's environment (`$LC_ALL`/`$LANG` starting with `zh` → Chinese, anything else → English), and can be forced with `RELEASE_LANG=zh` or `RELEASE_LANG=en`.

## Determine the user's intent, then take one of two paths

**A. The project doesn't have the pipeline yet → install it first**
**B. The project already has `scripts/release.sh` → run the release directly**

## A. Install into a project

1. Copy this skill's 3 templates into the target repo:
   - `templates/release.sh` → `scripts/release.sh` (generic engine, **do not modify its contents**, `chmod +x`)
   - `templates/release.config.sh` → `scripts/release.config.sh` (fill in every `<EDIT:...>`; look up `APP_ID` with `asc apps list --bundle-id <project bundle id>` — never fill it from memory)
   - `templates/ios-release.yml` → `.github/workflows/ios-release.yml` (fill in every `# EDIT`: WORKSPACE or PROJECT, PBXPROJ, SCHEME, BUNDLE_ID, ASC_APP_ID, DEVELOPMENT_TEAM, ASC Key/Issuer; for macOS apps change `DESTINATION` to `generic/platform=macOS`)
2. Add `ITSAppUsesNonExemptEncryption` = `NO` to the project's Info.plist (if only system-level crypto is used); otherwise every build needs manual export-compliance answers
3. `ExportOptions.plist`: if absent, run `./scripts/release.sh --gen-export-plist` (defaults to app-store-connect; `development` / `release-testing` / `enterprise` also available)
4. `./scripts/release.sh --check` — interactive guidance to set up gh login, the GitHub secret `ASC_API_KEY_P8` (enter the .p8 path to auto-base64 and store), asc auth, and a **strict check that APP_ID and the pbxproj bundle id point to the same app** (with a one-key config rewrite on mismatch). All green = installed

## B. Run a release

First determine whether this is a **first release** or an **update** — the What's New behavior differs:

| | First release (no live version on ASC yet) | Update (a live version exists) |
|---|---|---|
| Metadata/screenshots | Must be filled manually on the ASC website first (the script won't) | Copied automatically from the previous version |
| What's New | ASC rejects the field with 409; the script auto-skips the notes phase and keeps the copy files | One file per `LOCALES` language is mandatory; missing files abort |

```bash
# 1. Write What's New (mandatory for updates; one file per LOCALES language)
mkdir -p release-notes/<new-version> && $EDITOR release-notes/<new-version>/<locale>.txt

# 2. One command runs the whole pipeline (~20-40 min, ends in Waiting for Review)
./scripts/release.sh <new-version>          # e.g. 1.20; build number auto = max(local, ASC) + 1
```

### Where the What's New copy comes from

When the user hasn't provided copy, **you draft it and get their confirmation** — don't let the script machine-translate:

1. `git log --oneline --no-merges <previous tag>..HEAD` for the changes
2. Group by feat/fix/perf/refactor; keep only **user-visible** features/fixes/experience improvements; drop CI, signing, refactors, dependency bumps and other internals
3. One item per line, numbered `1.` `2.`, at most 5 items
4. Write the primary language first (e.g. zh-Hans), confirm, then translate into the remaining `LOCALES` languages and write each to `release-notes/<version>/<locale>.txt`
5. `LOCALES` must cover **every language enabled on ASC** — missing locales will abort the notes phase (use `--allow-stale-release-notes <locale>` to explicitly allow a locale to keep old copy)

## Key semantics (use these when explaining to the user)

- **On failure, rerun the same command**: the script skips completed phases based on real ASC / GitHub state — no duplicate bump, no duplicate submission
- `--from <phase>` forces resumption from a phase: `bump|push|ci|build|stage|notes|submit`
- `--through <phase>` stops after the specified phase (e.g. `--through notes` completes everything up to What's New but does not submit)
- `--stop-before-submit` is shorthand for `--through notes`
- `--dry-run` only prints the plan; `--yes` is non-interactive (all confirmations take the recommended option; for agents/CI)
- `--quiet` forces single-line CI polling (useful when a TTY is allocated but full-screen `gh run watch` is undesirable)
- `--strict` treats validate warnings as blocking (recommended for production releases)
- `--allow-dirty-pbxproj` permits release when pbxproj has pre-existing uncommitted changes — only version fields are staged, your other changes are preserved
- `--allow-stale-release-notes <locale>` explicitly allows a specific ASC-enabled locale to keep old What's New copy (must be specified per-locale)
- **Build number = max(local project builds, ASC existing builds) + 1** — prevents collisions with builds from other machines or Xcode Cloud
- After bump the script prints a **per-target version matrix**; any out-of-sync target (typically a Widget / Intents Extension using xcconfig) aborts the run
- CI waiting is bound to a **run id**: only the run triggered by the commit the current tag points to is watched; re-tagging invalidates the old run, so it never waits on the wrong one
- When `stage` finds a `PREPARE_FOR_SUBMISSION` draft with a different version number on ASC, it offers three options: rename in place (recommended, keeps metadata) / delete and recreate / abort
- `validate` results print grouped by error / warning / info; blocking items abort
- **Submit is transactional**: the submission ID is persisted immediately on success; if interrupted (Ctrl-C), the script reconciles and prints the submission ID — status query failures do not negate a successful submission
- The only scenario requiring human judgment: **source changed after the build was uploaded to ASC** — you must manually bump the build +1 and rerun (ASC permanently forbids build-number reuse); the script points this out

## After submission

```bash
./scripts/release.sh --watch-submission <submissionId>   # poll to a terminal state; macOS notification + (optional) webhook
```

The `submissionId` is printed at the end of the script. If rejected, check ASC → Resolution Center for the cited guideline, fix, and resume with `--from stage`.

## Which command to use for a manual submission

`asc review submit --app <APP_ID> --version-id <VERSION_ID> --build <BUILD_ID> --confirm` (run `--dry-run` first to inspect wouldSubmit).

**Do not use `asc publish appstore`** — it is the full "upload IPA + create version + submit" pipeline with a mandatory `--ipa`; when the build was already uploaded by CI it aborts with
`The bundle version must be higher than the previously uploaded version.`

## Troubleshooting

asc CLI pitfalls (flag spelling, encryption declaration, version 409s, the two state field names, runner choice, output swallowed by the terminal, etc.) are in [reference.md](reference.md).
