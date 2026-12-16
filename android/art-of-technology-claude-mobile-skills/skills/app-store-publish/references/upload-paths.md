# Upload paths, side by side

Confidence marks: `[verified]` = read off a primary vendor source on 2026-08-05. `[snippet]` =
secondary source only. `[unverified]` = not confirmed anywhere.

---

## Apple's own list

`[verified: https://developer.apple.com/help/app-store-connect/manage-builds/upload-builds/]`

1. **Xcode** organizer — iOS apps need Xcode 6+; builds must be made with Xcode 16 or later. The
   page carries the note "Starting in 2026, Xcode 14 or later will be required."
2. **Transporter** — free macOS app, Mac App Store id `1450874784`. Shows delivery progress,
   warnings, errors and delivery logs. Supports all target types.
3. **`altool`** via `xcrun` — validate and upload from the command line. Supports all target types.
4. **App Store Connect API** — `POST /v1/buildUploads`, JWT auth.
5. **Xcode Cloud**.

Requirements from that page, all `[verified]`:

- The build must be **processed by Apple** before it appears in App Store Connect. You get an email
  when processing finishes.
- Bundle id + version number associate the upload with the app record.
- **Export compliance** information may be required for beta builds.
- The uploader needs role Account Holder, Admin, App Manager, or Developer.

---

## `xcrun altool`

### Documented forms

`[verified: same page]`

```
xcrun altool --validate-app -f <file> -t <platform> -u <username> [-p <password>] [--output-format xml]
xcrun altool --upload-app   -f <file> -t <platform> -u <username> [-p <password>] [--output-format xml]
```

### With an API key

```bash
xcrun altool --validate-app \
  -f build/export/MyApp.ipa \
  -t ios \
  --apiKey ABC1234567 \
  --apiIssuer 6053b7fe-68a8-4acb-89be-165aa6465141 \
  --output-format xml

xcrun altool --upload-app \
  -f build/export/MyApp.ipa \
  -t ios \
  --apiKey ABC1234567 \
  --apiIssuer 6053b7fe-68a8-4acb-89be-165aa6465141
```

`--apiKey` and `--apiIssuer` are `[verified]` as altool credential flags (TN3147). Apple's
upload-builds page documents only the `-u <username>` form, so **combining them with
`--upload-app` is `[snippet]`** — near-certain, and used everywhere in practice, but not read off an
Apple page in one piece.

`-t` accepts `ios`, `macos`, `appletvos`, `visionos` `[unverified]`. Run `xcrun altool --help` to
confirm on the machine rather than trusting this list.

### `--output-format xml`

Produces a parseable plist on stdout instead of prose. Use it in scripts; the human-readable form
changes between Xcode releases and is not safe to grep.

### Deprecation — the correction that matters

`altool` is deprecated **for notarization only**. Verbatim from
`[verified: https://developer.apple.com/documentation/technotes/tn3147-migrating-to-the-latest-notarization-tool]`:

> Apple has deprecated `altool` for the purposes of notarization… However, `altool` is still a good
> way to perform other tasks, like **submitting an app to the App Store**.

and:

> Remember that `notarytool` only replaces the notarization aspects of `altool`. If you use `altool`
> for other tasks, like submitting an app to the App Store, continue to use it for that.

**Do not rewrite an `altool --upload-app` call as `notarytool`.** They do different things.

---

## `xcrun notarytool` — macOS distribution, not iOS

Notarization is for Mac software distributed **outside** the Mac App Store. It has no role in an
iOS TestFlight or App Store flow. Included here only so the distinction is unambiguous.

`[verified: TN3147]` unless noted:

- Ships with Xcode 13 and later. Pin the toolchain with `sudo xcode-select --switch` or
  `DEVELOPER_DIR=…`.
- Credentials: an app-specific password (`--apple-id --team-id --password`) or an ASC API key
  (`--issuer <UUID> --key-id <KEYID> --key <path-to-p8>`). With the API key you do not pass an Apple
  ID — notarytool derives it from the issuer.
- `xcrun notarytool history <creds>` tests credentials.
- `xcrun notarytool submit <creds> <path-to-file>` submits.
- **Individual (non-team) API keys cannot use notarytool** `[verified: fastlane docs]`.
- `--wait`, `notarytool store-credentials <profile-name>`, `--keychain-profile <name>`,
  `notarytool log <submission-id>`, and `xcrun stapler staple MyApp.app` are `[unverified]`.

```bash
xcrun notarytool submit MyMacApp.zip \
  --key ~/private_keys/AuthKey_ABC1234567.p8 \
  --key-id ABC1234567 \
  --issuer 6053b7fe-68a8-4acb-89be-165aa6465141
```

---

## Transporter

`[verified: upload-builds page]`

macOS GUI app from the Mac App Store (id `1450874784`). Shows delivery progress, warnings, errors
and delivery logs; supports all target types; authenticates with the same App Store Connect JWTs
used for the API.

**When it earns its place:** a large upload a human wants to watch, or an `altool` failure whose
message is unhelpful — Transporter's delivery log is more legible than altool's. It is not
scriptable, so it is a diagnostic tool in an automated pipeline, not a step in one.

A command-line `iTMSTransporter` binary also exists inside the app bundle. Its invocation was not
verified during research — treat any `iTMSTransporter` command line as `[unverified]` and prefer
`altool`.

---

## fastlane

Action ↔ tool mapping `[unverified as a documented mapping, universally used]`:
`build_app` = gym, `upload_to_testflight` = pilot, `upload_to_app_store` = deliver,
`sync_code_signing` = match, `get_certificates` = cert, `get_provisioning_profile` = sigh.

| Task | Action | CLI |
|---|---|---|
| Upload a build to TestFlight | `upload_to_testflight` | `fastlane pilot upload` |
| Distribute an already-uploaded build | `upload_to_testflight(distribute_only: true)` | `fastlane pilot distribute` |
| Upload binary + metadata + submit | `upload_to_app_store` | `fastlane deliver` |

`fastlane pilot distribute --api_key_path fastlane/asc_key.json` is `[verified]` as an exact CLI
form. Every other CLI flag spelling in this table is `[unverified]` — the underlying **action option
keys** are verified (see `fastlane-lanes.md`), but fastlane's CLI flag names are not always the same
string. Run `fastlane pilot --help` / `fastlane deliver --help` before scripting a flag.

---

## Choosing

| Situation | Path |
|---|---|
| CI, TestFlight only, no Ruby | `altool --validate-app` then `altool --upload-app` |
| CI, TestFlight with changelog + groups + notification | `fastlane pilot` |
| Release with metadata and screenshots managed in the repo | `fastlane deliver` |
| No Xcode toolchain at all (a Linux runner) | App Store Connect API `POST /v1/buildUploads` — but you cannot build an iOS app there anyway, so this only applies when a Mac produced the `.ipa` earlier in the pipeline |
| Debugging an opaque upload failure | Transporter, once, by hand |

Do not mix paths inside one release. Each maintains its own idea of what has been uploaded, and
reconciling them after a half-failed run is worse than starting over with a fresh build number.
