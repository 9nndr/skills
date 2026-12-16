# CI from the first build, and the secret inventory for both platforms

Research date 2026-08-06. Confidence marks are as declared in `../SKILL.md`.

**Do not write the workflows here.** All three already exist, complete, in the skills that own them:

| Job | Workflow |
| :--- | :--- |
| Build and sign an Android release | `../../android-build-sign/references/github-actions.md` |
| Upload an AAB to Play and move tracks | `../../play-store-publish/references/github-actions.md` |
| Build, sign, and export an iOS `.ipa` on a macOS runner | `../../ios-build-sign/references/github-actions.md` |
| Upload to TestFlight / submit | `../../app-store-publish/references/Fastfile`, annotated in `../../app-store-publish/references/fastlane-lanes.md` |

This file exists for the two things none of them can cover alone: **the combined secret inventory**,
and **why this is a phase 4 task and not a phase 9 one**.

## Why now

Retrofitting CI onto a working release process means re-solving signing on a machine you cannot open,
against a process someone has already learned to do by hand. Doing it in phase 4 means:

- signing is solved **once**, on the runner, where it has to work anyway
- the release is reproducible from a clean checkout by definition, because that is all a runner has
- no secret ever needs to exist on a laptop, so there is nothing to leak later
- version bumps are a rule in the pipeline rather than a person editing a file, which is what keeps
  `versionCode` monotonic and iOS build numbers strictly increasing `[verified]`
- the first person to join the project can ship on day one

The pipeline that uploaded a blank shell in week one is the pipeline that ships version 4.2. It never
needs rewriting, only extending.

## The hard constraint: macOS

**`xcodebuild`, `xcrun`, and `simctl` do not exist on Linux or Windows, and no skill in this plugin can
fake them** `[verified]`. The iOS half of the pipeline must run on macOS. Options:

- a `macos-*` GitHub Actions runner — **pin the version**: `macos-latest` rotates its default Xcode
  without notice, and a rotation changes both the SDK and the `method` values `-exportArchive` accepts
  `[verified]`. Pin with `sudo xcode-select -s /Applications/Xcode_16.4.app`
- Xcode Cloud
- a Mac you control, as a self-hosted runner

What *can* be done from Linux: edit the project, write the `ExportOptions.plist` and the workflow,
compute the next build number against the App Store Connect API, and prepare secrets `[verified]`. None
of it produces a binary. Decide the macOS story **before** phase 2, because it determines how the
signing secrets are stored.

Android has no equivalent constraint — `ubuntu-latest` is fine.

## Secret inventory

Every value the two pipelines need, in one table. Names follow the sibling workflows; copy them
character-for-character from the workflow you actually use, because a near-miss on an environment
variable name fails three steps later `[verified]`.

### Android

| Secret | What it is | Where it comes from |
| :--- | :--- | :--- |
| Keystore, base64-encoded | the upload keystore file | `base64 -w0 myapp-upload.jks` — never commit the raw file |
| Keystore password | store password | keystore creation |
| Key alias | e.g. `upload` | keystore creation |
| Key password | key password | keystore creation |
| Play service-account JSON | the whole JSON key file | Google Cloud → IAM → Service Accounts → Keys |

### iOS

| Secret | What it is | Where it comes from |
| :--- | :--- | :--- |
| Distribution certificate `.p12`, base64 | signing identity plus private key | exported from Keychain, or managed by `fastlane match` |
| `.p12` password | set at export | you |
| Provisioning profile, base64 | App Store distribution profile | Developer Portal, or `match` |
| Keychain password | an ephemeral password for the CI keychain | invent per run |
| ASC API key `.p8` contents | the private key | App Store Connect → Users and Access → Integrations. **It downloads exactly once and Apple keeps no copy** `[verified]` |
| ASC Key ID | short id | shown next to the key |
| ASC Issuer ID | one per account | top of the Keys tab `[verified]` |
| `MATCH_PASSWORD` and the certificates repo credentials | only if using `fastlane match` | `../../ios-build-sign/references/match.md` |

The ASC key must be **team-scoped, not individual** — individual keys cannot use the Provisioning
endpoints, Sales and Finance, or `notarytool` `[verified]`. Tools locate the file from the key id alone
when it is placed at `~/private_keys/`, `~/.private_keys/`, or `~/.appstoreconnect/private_keys/`, named
`AuthKey_<KEYID>.p8` `[verified]`.

### Rules for all of them

- **Back the originals up to a secret manager, in two independent places, before you use them.** The
  `.p8` cannot be re-downloaded `[verified]`. A lost Android *upload* key is recoverable through Play
  App Signing; a lost *app signing* key on an app not enrolled in Play App Signing is not recoverable
  at all — the app must be republished under a new package name `[verified]`.
- Store them as CI secrets, never in the repo, and add every filename to `.gitignore` as a backstop.
- **Never print a key, a password, a `.p8`, `MATCH_PASSWORD`, or the service-account JSON into a
  transcript or a CI log** `[verified: stated by both publish skills]`. That includes `set -x`, a
  helpful `cat` while debugging, and an error handler that dumps the environment.
- Prefer `base64 -w0` (single line) when stuffing a binary into a secret. A wrapped base64 blob
  produces a decode error that looks like a signing error.
- Rotate on personnel change. Write down who can rotate each one — an unrotatable secret held by
  someone who has left is a release outage waiting for a date.

## Shape of the pipeline

Two workflows, not one. They have different runners, different failure modes, and different review
gates, and coupling them means an Apple problem blocks an Android release.

```
.github/workflows/
├── release-android.yml     # ubuntu-latest: bundleRelease → verify → upload internal → mapping
└── release-ios.yml         # macos-<pinned>: keychain → archive → export → validate → TestFlight
```

Both triggered the same way:

- **`workflow_dispatch`** with a track/group input, from the first day. This is what you use in phase 3.
- **a tag push** (`v*`) once the version rule is settled, so the artifact is traceable to a commit.

Deliberately **not** on every push to `main`. Uploads consume version numbers, and version numbers are
finite in the only direction that matters — a burned `versionCode` is burned for the life of the app
`[verified]`. Google's own guidance is not to publish alpha/beta updates more than once daily, and
production less often than that `[verified]`.

Have each workflow **fail loudly on a missing secret** at the first step rather than fifteen minutes
later inside a signing command. The whole point of writing these in phase 4 is that the failure is
cheap.

## Version numbers in CI

Pick one rule per platform in phase 3 and never revisit it:

- **Android `versionCode`**: a strictly increasing integer. `github.run_number` offset by a constant is
  simple and monotonic; a date-derived scheme also works. Never a hand-edited literal. Codes are never
  reusable, on any track, including releases later deleted `[verified]`.
- **iOS `CURRENT_PROJECT_VERSION`**: strictly higher than every build already uploaded for the current
  marketing version. `fastlane`'s `app_store_build_number` + 1 queries App Store Connect for the real
  answer, which is better than any local counter `[verified]`.
- **Marketing version / `versionName`**: human, set deliberately per release. The only number in the
  set a person should type.

## Before leaving phase 4

- [ ] Both workflows have run green at least twice, at consecutive versions
- [ ] Every secret is in the CI provider and in a secret manager, and nowhere else
- [ ] The iOS runner's Xcode version is **pinned**, and the pin is a value someone can find and change
- [ ] Neither log contains a secret. Read one end to end and check
- [ ] A second person can trigger a release without asking anyone for a file
- [ ] The version-number rule is code, not a convention in someone's head
