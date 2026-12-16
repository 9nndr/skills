# Archive and export

Confidence legend: `[verified]` read from a primary source on 2026-08-05, `[snippet]` search-result
excerpt only, `[unverified]` model knowledge. **The `method` value list in §3 is `[snippet]` and must
not be trusted** — run `xcodebuild -help` on the build machine and read the current values. Apple
publishes no web copy of the `xcodebuild` man page and the community mirror was blocked at the proxy.

## 1. Archive

```bash
xcodebuild \
  -workspace MyApp.xcworkspace \
  -scheme MyApp \
  -configuration Release \
  -destination 'generic/platform=iOS' \
  -archivePath "$PWD/build/MyApp.xcarchive" \
  -allowProvisioningUpdates \
  -authenticationKeyPath "$PWD/private_keys/AuthKey_ABC1234567.p8" \
  -authenticationKeyID ABC1234567 \
  -authenticationKeyIssuerID 6053b7fe-68a8-4acb-89be-165aa6465141 \
  MARKETING_VERSION=3.8.0 \
  CURRENT_PROJECT_VERSION=413 \
  archive
```

`[unverified]` for the invocation shape as a whole; the individual flags are noted below.

- Use `-project MyApp.xcodeproj` instead of `-workspace` **only** for a bare project with no
  CocoaPods and no workspace (`discovery.md` §2).
- **`-destination 'generic/platform=iOS'` is what makes this a device archive** rather than a
  simulator build `[unverified]`. Omitting it on a machine with a default simulator destination
  produces an archive that cannot be exported for the App Store, and the error arrives at export
  time rather than build time.
- `archive` goes **last**, after all flags and build-setting overrides. Build settings passed as
  `KEY=value` override the project for every target in the scheme.
- Drop `-allowProvisioningUpdates` and the three `-authenticationKey*` flags entirely if you are
  signing manually with profiles already installed. They exist to let xcodebuild reach Apple; a
  fully manual build should not need to.

### The CI flags

| Flag | Meaning |
|---|---|
| `-allowProvisioningUpdates` | Allow xcodebuild to talk to the Apple Developer website. For automatically-signed targets it creates/updates profiles, App IDs and certificates; for manually-signed targets it downloads missing or updated provisioning profiles. `[snippet — quoting the man page]` |
| `-authenticationKeyPath <path>` | Path to an App Store Connect authentication key (`.p8`). Requires `-authenticationKeyID` and `-authenticationKeyIssuerID`. `[snippet]` |
| `-authenticationKeyID <id>` | The key identifier for the key at `-authenticationKeyPath`. `[snippet]` |
| `-authenticationKeyIssuerID <uuid>` | The App Store Connect issuer identifier for that key. `[snippet]` |
| `-allowProvisioningDeviceRegistration` | Permit registering the destination device in the portal. Development and ad-hoc only. `[unverified]` |

The three `-authenticationKey*` flags are the only supported way to use
`-allowProvisioningUpdates` on a machine with no signed-in Xcode account `[unverified]`. Without
them xcodebuild falls back to the Xcode account store and fails on a fresh runner. They must be
passed together; two out of three is an error.

### Making the output readable

Raw `xcodebuild` output is enormous and buries the one line that matters.

```bash
set -o pipefail
NSUnbufferedIO=YES xcodebuild … archive 2>&1 | xcbeautify
```

`set -o pipefail` is not optional — without it the pipeline reports the exit status of `xcbeautify`,
and every failed build looks green. `NSUnbufferedIO=YES` stops Xcode buffering output into
multi-minute silences. `xcbeautify` is the maintained formatter; `xcpretty` is the older one. Both
swallow output, so also keep the raw log:

```bash
NSUnbufferedIO=YES xcodebuild … archive 2>&1 | tee build/xcodebuild.log | xcbeautify
```

Adding `-resultBundlePath build/result.xcresult` gives a machine-readable bundle you can upload as a
CI artifact and open in Xcode afterwards `[unverified]`.

### What an archive contains

```
MyApp.xcarchive/
├── Info.plist                       # ApplicationProperties: bundle id, versions, signing identity
├── Products/Applications/MyApp.app  # the signed app, with PlugIns/, Watch/, Frameworks/
├── dSYMs/                           # MyApp.app.dSYM, plus one per framework
└── BCSymbolMaps/                    # legacy bitcode artefact; absent on modern Xcode
```

Read the archive's own summary before exporting — it is the fastest confirmation that the versions
and the signing identity are what you intended:

```bash
/usr/libexec/PlistBuddy -c 'Print :ApplicationProperties' build/MyApp.xcarchive/Info.plist
```

**Keep the `dSYMs/` directory.** It is not inside the `.ipa`; if the archive is discarded, crash
reports for that build can never be symbolicated. Archive it as a CI artifact alongside the `.ipa`.

## 2. Export

```bash
xcodebuild -exportArchive \
  -archivePath "$PWD/build/MyApp.xcarchive" \
  -exportPath  "$PWD/build/export" \
  -exportOptionsPlist "$PWD/ExportOptions.plist" \
  -allowProvisioningUpdates \
  -authenticationKeyPath "$PWD/private_keys/AuthKey_ABC1234567.p8" \
  -authenticationKeyID ABC1234567 \
  -authenticationKeyIssuerID 6053b7fe-68a8-4acb-89be-165aa6465141
```

Produces, in `build/export/` `[unverified]`:

| File | What it is |
|---|---|
| `MyApp.ipa` | The signed archive. This is the deliverable |
| `DistributionSummary.plist` | Per-bundle summary: signing identity, profile, entitlements |
| `ExportOptions.plist` | The options actually applied, including defaults you did not set |
| `Packaging.log` | The export log. First place to look on a failure |

Read `DistributionSummary.plist` on every build. It is the cheapest possible confirmation that each
embedded bundle got the profile you meant:

```bash
plutil -p build/export/DistributionSummary.plist
```

## 3. The `method` key — the trap

**Run this on the build machine and read the answer:**

```bash
xcodebuild -help | grep -A5 -i 'method'
```

`xcodebuild -help` prints the `method` values the **installed** Xcode accepts, and the list varies by
archive type. Do not hardcode a value from any document, including this one.

Reported current values `[snippet — a search result quoting `xcodebuild -help`]`:
`app-store-connect`, `release-testing`, `enterprise`, `debugging`, `developer-id`,
`mac-application`, `validation`. The old names are deprecated aliases:

| Old name | Current name |
|---|---|
| `app-store` | `app-store-connect` |
| `ad-hoc` | `release-testing` |
| `development` | `debugging` |

Xcode 15.4 emits `Command line name "ad-hoc" is deprecated. Use "release-testing" instead.`
`[snippet]`. The default when `method` is omitted is `debugging` (formerly `development`)
`[snippet]` — which silently produces a development-signed build that App Store Connect rejects, so
always set it explicitly.

Practical rule `[unverified]`: `xcodebuild -version` first. Xcode 15.3+ → `app-store-connect`.
Xcode ≤15.2 → `app-store`. Recent Xcode accepts both, warning on the old one, so
`app-store-connect` is the safer default for any toolchain you know is 15.3 or newer. If the export
fails complaining about the `method` value, that is the whole diagnosis: run `xcodebuild -help`.

## 4. ExportOptions.plist — App Store, manual signing

This is the CI-appropriate version. Manual signing is deterministic; see `signing-concepts.md` §5.

```xml
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN"
  "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>method</key>
    <string>app-store-connect</string>

    <key>destination</key>
    <string>export</string>

    <key>teamID</key>
    <string>ABCDE12345</string>

    <key>signingStyle</key>
    <string>manual</string>

    <key>signingCertificate</key>
    <string>Apple Distribution</string>

    <key>provisioningProfiles</key>
    <dict>
        <key>com.example.myapp</key>
        <string>match AppStore com.example.myapp</string>
        <key>com.example.myapp.NotificationService</key>
        <string>match AppStore com.example.myapp.NotificationService</string>
        <key>com.example.myapp.watchkitapp</key>
        <string>match AppStore com.example.myapp.watchkitapp</string>
    </dict>

    <key>uploadSymbols</key>
    <true/>

    <key>stripSwiftSymbols</key>
    <true/>

    <key>manageAppVersionAndBuildNumber</key>
    <false/>
</dict>
</plist>
```

**Every embedded bundle needs its own entry in `provisioningProfiles`** — app extensions, widgets,
watch app, App Clip — or the export fails `[unverified]`. Get the list from `discovery.md` §5, and
get the profile names from the installed profiles rather than guessing (`match.md` §9).

`destination` is `export` (write the `.ipa` locally) or `upload` (send straight to App Store
Connect). **Keep it on `export`.** Uploading from inside the export step skips verification
entirely, and the upload leg belongs to the `app-store-publish` skill.

### Automatic-signing variant

If the project genuinely uses automatic signing, drop `signingCertificate` and
`provisioningProfiles` and set:

```xml
    <key>signingStyle</key>
    <string>automatic</string>
```

Keep `teamID` — without it, an export on a machine with access to several teams picks one, and the
one it picks is not reliably yours.

## 5. ExportOptions key reference

Source for the key list, types and defaults: an archived `xcodebuild --help` dump `[verified:
https://gist.github.com/jessedc/12a74aff88d06e669cf1c9999408c62c]` — **but that dump predates
Xcode 12**, so its `method` value list is stale. Use §3.

| Key | Type | Meaning |
|---|---|---|
| `method` | String | How to export. Value list varies by Xcode — see §3. Defaults to `debugging` |
| `destination` | String | `export` (write locally) or `upload` (send to App Store Connect) |
| `signingStyle` | String | `manual` or `automatic`. Defaults to `automatic` for automatically-signed archives |
| `teamID` | String | Developer Portal team for export. Defaults to the team used to build the archive |
| `signingCertificate` | String | Certificate name, SHA-1 hash, or automatic selector. Manual signing only |
| `provisioningProfiles` | Dictionary | bundle-id → profile name or UUID. Manual signing only |
| `uploadSymbols` | Bool | Include dSYMs in the package. Default YES. App Store exports |
| `stripSwiftSymbols` | Bool | Strip symbols from Swift libraries. Default YES |
| `generateAppStoreInformation` | Bool | Generate App Store Information for upload. Default NO |
| `manageAppVersionAndBuildNumber` | Bool | Let Xcode auto-increment the build number on upload. **`[unverified]` — absent from the dump above.** Set it `false`; see `versioning.md` §5 |
| `compileBitcode` | Bool | Re-compile from bitcode. Default YES. **Bitcode is dead — irrelevant on Xcode 14+** |
| `uploadBitcode` | Bool | Legacy. Bitcode was removed in Xcode 14 |

## 6. Two-command summary

```bash
set -euo pipefail

ARCHIVE="$PWD/build/MyApp.xcarchive"
EXPORT="$PWD/build/export"
rm -rf "$ARCHIVE" "$EXPORT"

NSUnbufferedIO=YES xcodebuild \
  -workspace MyApp.xcworkspace -scheme MyApp -configuration Release \
  -destination 'generic/platform=iOS' \
  -archivePath "$ARCHIVE" \
  -resultBundlePath "$PWD/build/result.xcresult" \
  CURRENT_PROJECT_VERSION="$BUILD_NUMBER" \
  archive 2>&1 | tee build/archive.log | xcbeautify

NSUnbufferedIO=YES xcodebuild -exportArchive \
  -archivePath "$ARCHIVE" \
  -exportPath  "$EXPORT" \
  -exportOptionsPlist "$PWD/ExportOptions.plist" \
  2>&1 | tee build/export.log | xcbeautify

ls -lh "$EXPORT"/*.ipa
```

Then verify — `verification.md`. Never hand off an `.ipa` that has not been through it.

## 7. Checklist

- [ ] `xcodebuild -version` recorded, and `method` confirmed with `xcodebuild -help` on **this** machine
- [ ] `-destination 'generic/platform=iOS'` present on the archive
- [ ] Build number set explicitly and higher than the last upload
- [ ] Every embedded bundle has a `provisioningProfiles` entry
- [ ] `destination` is `export`, not `upload`
- [ ] `manageAppVersionAndBuildNumber` is `false`
- [ ] `set -o pipefail` is in effect wherever output is piped to a formatter
- [ ] `DistributionSummary.plist` read; `dSYMs/` archived alongside the `.ipa`
