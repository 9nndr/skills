# Troubleshooting Reference (battle-tested pitfalls)

## Which command actually submits for review (most common trap)

**Build already uploaded, you just want to submit → use `asc review submit`:**

```bash
asc review submit --app <APP_ID> --version-id <VERSION_ID> --build <BUILD_ID> --dry-run   # inspect wouldSubmit / alreadyAttached first
asc review submit --app <APP_ID> --version-id <VERSION_ID> --build <BUILD_ID> --confirm
```

**`asc publish appstore` is NOT a general-purpose submit entry point.** It is a full "upload IPA + create version + submit" pipeline; `--ipa` is required and the first step is always an upload.
If the build was already uploaded by CI (or attached), it fails right at the upload step:

> The bundle version must be higher than the previously uploaded version.

That's not a version-number misconfiguration — it's the wrong command. Switch to `asc review submit`.
This skill's `release.sh` uses `asc release stage` + `asc review submit` throughout and never touches `publish appstore`.

## asc CLI usage notes

| Intent | Correct command | Common mistake |
|------|---------|---------|
| Set build export compliance | `asc builds update --build-id <ID> --uses-non-exempt-encryption=false` | `--build` is deprecated and cannot be combined with `--app` |
| List/update version localizations | `asc localizations list --version <VERSION_ID>` | 1) `localizations` is a top-level command — there is no `asc versions localizations`; 2) the flag is `--version`, not `--version-id` (pass the version UUID as its value) |
| Update What's New | `asc localizations update --version <VERSION_ID> --locale zh-Hans --whats-new "..."` | A first release (no live version on ASC yet) does not accept whatsNew — writes are rejected with 409 |
| Create version + copy metadata + attach build | `asc release stage --app <APP_ID> --version <V> --build <BUILD_ID> --copy-metadata-from <previous> --confirm` | A non-zero exit may just be readiness warnings (e.g. missing encryption declaration); fix them without re-running stage |
| Attach build to an existing version | `asc versions attach-build --version-id <VERSION_ID> --build <BUILD_ID>` | Don't `release stage` again when the version exists — that 409s |
| Rename an existing draft's version string | `asc versions update --version-id <ID> --version 1.01 --release-type AFTER_APPROVAL` | Safer than delete-and-recreate when a draft was created manually (keeps filled metadata/screenshots) |
| Delete a draft version | `asc versions delete --version-id <ID> --confirm` | `--confirm` is mandatory; only PREPARE_FOR_SUBMISSION versions can be deleted |
| Find App ID by bundle id | `asc apps list --bundle-id <BID> --output json` | Server-side filtering — don't pull the full apps list and grep it yourself |
| Pre-submit validation | `asc validate --app <APP_ID> --version-id <VERSION_ID> --platform IOS` | errors/blocking must be zero before submitting |
| Submit for review | `asc review submit --app <APP_ID> --version-id <VERSION_ID> --build <BUILD_ID> --confirm` | Don't use `publish appstore` (see section above) |
| Review status | `asc submit status --id <submissionId>` or `--version-id <VERSION_ID>` | The `--id` response has no versionString — only id/state/createdDate |

## Version state comes under two field names

`asc versions list` returns both `appStoreState` (old) and `appVersionState` (new). A live app is `READY_FOR_SALE`
in the old field and `READY_FOR_DISTRIBUTION` in the new one. Matching only one of them misses cases; the script accepts both.


## Frequent failures

**1. validate reports "build encryption state is not set"**
Quick fix: `asc builds update --build-id <ID> --uses-non-exempt-encryption=false`.
Permanent fix: add `ITSAppUsesNonExemptEncryption` = `NO` to Info.plist so every future build carries it automatically.

**2. asc/gh output appears empty in the terminal**
The output got swallowed by the terminal UI. Redirect to a file and read it: `asc ... --output json > /tmp/out.json 2>&1; cat /tmp/out.json`.

**3. Retrying after a CI failure**
- Build **not** uploaded to ASC: the same build number can be reused; `git tag -f <tag> && git push -f origin <tag>` retriggers (release.sh does this automatically)
- Build **already** uploaded to ASC: you must bump the build number and tag anew — ASC permanently rejects reused build numbers

**4. ASC build processing time**
After a successful upload, processingState usually turns VALID within 5–15 minutes (as fast as 2 minutes for small apps); the script polls with a 30-minute timeout.

**4b. stage reports "You cannot create a new version of the App in the current state"**
ASC allows only one in-flight version at a time — usually a manually created `PREPARE_FOR_SUBMISSION` draft is holding the slot.
The stage phase of `release.sh` automatically offers three options (rename-in-place / delete-and-recreate / abort); to handle it manually:
rename with `asc versions update --version-id <draft ID> --version <new version>` and resume with `--from stage`.

**5. `echo ===` in zsh reports "zsh: == not found"**
zsh treats a bare `==` as a special token; the script always runs under bash (`#!/usr/bin/env bash`).

**6. bash 3.2 compatibility (macOS default)**
Under `set -u`, `${#ARR[@]}` errors on an undefined array; test definedness with `[[ -n "${ARR+x}" ]]`.

**7. Version-string format mismatch causes `versions create` 409**
ASC calls it `1.0`, the script says `1.00` — same version, unequal strings, so `--copy-metadata-from 1.00` can't find the source.
The script normalizes before comparing (`1.00` ≡ `1.0` ≡ `1`) and falls back to "live version → most recently created version".

**8. First release has no What's New field**
When ASC has no live version at all, writing whatsNew to the first draft returns 409:
`The provided entity includes an attribute with a value that is invalid for this configuration`.
The script detects the missing live version, skips the notes phase, and keeps the copy files so they apply on the next release.

## GitHub-side parameters (only two required-ish)

| Parameter | Type | Required | How to set up |
|------|------|------|---------|
| `ASC_API_KEY_P8` | secret | yes | `base64 -i AuthKey_XXXX.p8 \| tr -d '\n' \| gh secret set ASC_API_KEY_P8` |
| `XCODE_VERSION` | variable | no | `gh variable set XCODE_VERSION --body "26.0"` |
| `RUNNER_LABEL` | variable | no | `gh variable set RUNNER_LABEL --body "macos-15"` (default macos-26) |

### Choosing between macos-26 and macos-15 runners

| | macos-26 | macos-15 |
|---|---|---|
| Xcode / SDK | 26.x + iOS 26 SDK | 16.x + iOS 18 SDK |
| Fits | Projects using iOS 26 APIs, new SwiftData features, Liquid Glass | Projects using iOS 18 APIs and below |
| Cost | Small ARM runner concurrency quota; first runs often sit "queued for a macOS ARM hosted runner" for 10–20 min | Much faster queueing |

Switch: `gh variable set RUNNER_LABEL --body macos-15` and change `XCODE_VERSION` to `16.x` (or delete the variable so the workflow uses the newest Xcode on the runner).
Note: the App Store enforces reasonably new SDKs — if an upload is rejected for an outdated SDK, move up to macos-26.

The `.p8` private key never enters the repo; generate it in ASC → Users and Access → Integrations → API Keys — it can only be downloaded once.

## What's New copy guidelines

Write user-visible features/fixes/experience improvements; never internal details (payment vulnerabilities, CI, signing, etc.). One `release-notes/<version>/<locale>.txt` per enabled language.
