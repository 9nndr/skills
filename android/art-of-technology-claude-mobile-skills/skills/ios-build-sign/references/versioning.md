# Versioning — MARKETING_VERSION and CURRENT_PROJECT_VERSION

Confidence legend: `[verified]` read from a primary source on 2026-08-05, `[snippet]` search-result
excerpt only, `[unverified]` model knowledge. **Almost everything in this file is `[unverified]`** —
Apple's version/build documentation was not reachable during research. The build-number *rule* in §2
is confirmed indirectly by the App Store Connect error string it produces, and `agvtool` behaviour
was not executed anywhere. Verify against a real upload before trusting the details.

## 1. The two numbers

| Concept | Info.plist key | Build setting (Xcode 11+) | Shown to | Example |
|---|---|---|---|---|
| Version / marketing version | `CFBundleShortVersionString` | `MARKETING_VERSION` | Users, on the App Store product page | `3.7.0` |
| Build number | `CFBundleVersion` | `CURRENT_PROJECT_VERSION` | TestFlight testers, App Store Connect build list | `412` |

Modern Xcode templates put the literal values in **build settings** and leave the Info.plist keys as
references:

```xml
<key>CFBundleShortVersionString</key>
<string>$(MARKETING_VERSION)</string>
<key>CFBundleVersion</key>
<string>$(CURRENT_PROJECT_VERSION)</string>
```

Older projects put literals straight in the Info.plist and have no `MARKETING_VERSION` at all.
Find out which you have before editing anything — `discovery.md` §4 prints both settings, and
their absence from `-showBuildSettings` output means the literals are in the plist:

```bash
/usr/libexec/PlistBuddy -c 'Print :CFBundleShortVersionString' MyApp/Info.plist
/usr/libexec/PlistBuddy -c 'Print :CFBundleVersion'            MyApp/Info.plist
```

Xcode 13+ projects often have **no Info.plist file on disk at all** — the keys are generated from
`INFOPLIST_KEY_*` build settings. In that case editing a plist is editing nothing; edit the build
settings.

## 2. Why the build number must increase

App Store Connect keys a build by the pair `(CFBundleShortVersionString, CFBundleVersion)`. Re-using
a pair that has ever been uploaded — including a build that was rejected, expired, or deleted — is
refused at upload time with:

> The bundle version must be higher than the previously uploaded version.

`[unverified]` — exact wording. The same failure also surfaces as `ITMS-4238` "Redundant Binary
Upload" `[snippet]`.

Practical rules:

- **Never reuse a build number**, even for a build nobody saw. There is no way to free one.
- The build number only has to increase **within a marketing version**. Bumping
  `MARKETING_VERSION` from `3.7.0` to `3.8.0` technically lets `CURRENT_PROJECT_VERSION` restart —
  but do not do it. A globally monotonic build number makes crash reports, TestFlight and your CI
  logs line up, and costs nothing.
- **Every embedded bundle must carry the same version and build number as the host app.** Widgets,
  notification-service extensions, watch apps, App Clips. A mismatch is rejected on upload:
  *"The value of CFBundleShortVersionString of the extension bundle must match that of its
  containing app"*. `[unverified — exact wording]`
- `CFBundleVersion` may contain dots (`1.2.3`) and is compared component-wise, but a plain
  monotonic integer is easier to reason about and to generate.

## 3. Setting them by hand

Build settings (the modern case) live in `project.pbxproj`. Editing that file with `sed` is a
recipe for a corrupt project — it appears once per build configuration per target, and a
half-applied edit produces a project Xcode refuses to open. Prefer, in order:

**a. `xcrun agvtool`** — run from the directory containing the `.xcodeproj`:

```bash
cd path/to/project-root

xcrun agvtool what-marketing-version        # read CFBundleShortVersionString
xcrun agvtool what-version                  # read CFBundleVersion

xcrun agvtool new-marketing-version 3.8.0   # set the marketing version
xcrun agvtool new-version -all 413          # set the build number on all targets
xcrun agvtool next-version -all             # increment the build number by 1
```

`[unverified]` throughout. Caveats that bite:

- `agvtool` requires `VERSIONING_SYSTEM = "apple-generic"` on the target. Without it,
  `new-version` reports success and changes nothing.
- It rewrites `project.pbxproj` and the Info.plist in place. Run it on a clean tree so
  `git diff` shows exactly what moved.
- `-all` covers all targets in the project, which is what you want for extensions — but it does
  **not** reach into a second `.xcodeproj` in the same workspace.

**b. `xcodebuild` override at build time** — does not touch the repo at all:

```bash
xcodebuild … archive \
  MARKETING_VERSION=3.8.0 \
  CURRENT_PROJECT_VERSION=413
```

Cleanest for CI: the build number is a property of the *build*, not of the source tree, and no
commit is generated. The drawback is that the number is not recorded in git, so pair it with a tag.
`[unverified]`

**c. `PlistBuddy`** — only for projects that still keep literals in an Info.plist:

```bash
/usr/libexec/PlistBuddy -c 'Set :CFBundleShortVersionString 3.8.0' MyApp/Info.plist
/usr/libexec/PlistBuddy -c 'Set :CFBundleVersion 413'             MyApp/Info.plist
```

Repeat for every extension's Info.plist.

## 4. Driving the build number from CI

Four strategies, best first.

### a. Ask App Store Connect what the last build was

The only source that cannot drift. fastlane exposes it, and `app_store_build_number` supports the
App Store Connect API key `[verified: fastlane's app-store-connect-api docs list
`app_store_build_number` among the API-key-capable tools]`:

```ruby
increment_build_number(
  build_number: app_store_build_number(api_key: api_key, live: false) + 1,
  xcodeproj: "MyApp.xcodeproj"
)
```

`live: false` asks for the highest build of the current *edit* version rather than the released one.
Without a fastlane toolchain, the equivalent is `GET /v1/builds` on the App Store Connect API
filtered by app and version, sorted descending. `[unverified]`

### b. CI run number

```yaml
env:
  BUILD_NUMBER: ${{ github.run_number }}
```

Monotonic, free, and never collides. Two caveats: it is per-workflow-file, so renaming the workflow
restarts the counter at 1; and re-running a failed job reuses the same number, which is usually what
you want but occasionally is not.

### c. Commit count

```bash
BUILD_NUMBER=$(git rev-list --count HEAD)
```

Monotonic on a linear history. A squash-merge or a rebase that drops commits makes it go
*backwards*, which App Store Connect will reject. Only safe on a strictly append-only main branch.

### d. Timestamp

```bash
BUILD_NUMBER=$(date -u +%Y%m%d%H%M)     # e.g. 202608051423
```

Always increases, needs no state, and is instantly readable. Downside: no relationship to anything
in the repo, and `CFBundleVersion` values that large are ugly in TestFlight.

### Wiring it in

```bash
xcodebuild -workspace MyApp.xcworkspace -scheme MyApp -configuration Release \
  -destination 'generic/platform=iOS' \
  -archivePath "$PWD/build/MyApp.xcarchive" \
  MARKETING_VERSION="$MARKETING_VERSION" \
  CURRENT_PROJECT_VERSION="$BUILD_NUMBER" \
  archive
```

Overriding on the command line propagates to every target in the scheme, which handles the
extensions problem for free — provided each extension actually references
`$(CURRENT_PROJECT_VERSION)` in its Info.plist rather than hardcoding a number.

## 5. Do not let Xcode manage it for you

`ExportOptions.plist` has a `manageAppVersionAndBuildNumber` key that lets Xcode auto-increment the
build number during export. `[unverified — this key is model knowledge; it is absent from the only
`xcodebuild -help` key dump readable during research]`

Set it to `<false/>`. Reasons:

- The number Xcode picks is not the number in your repo, your tag, or your release notes.
- It changes the binary after you verified it, so anything you checked with `codesign` was checked
  on a different artifact.
- It silently makes CI non-reproducible: the same commit exports different builds.

Decide the build number yourself, before the archive, and record it in the build log.

## 6. Checklist

- [ ] `MARKETING_VERSION` matches the version you intend to show on the App Store product page
- [ ] `CURRENT_PROJECT_VERSION` is strictly greater than every build ever uploaded for that version
- [ ] Every extension, widget, watch app and App Clip carries the identical pair
- [ ] `manageAppVersionAndBuildNumber` is `false` in `ExportOptions.plist`
- [ ] The build number is derived from something monotonic, and is printed in the build log
- [ ] The version/build pair is recorded next to the `.ipa` when handing off to `app-store-publish`
