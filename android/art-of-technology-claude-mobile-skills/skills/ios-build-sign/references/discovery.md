# Discovery — host, project, schemes, build settings

Confidence legend: `[verified]` read from a primary source during research on 2026-08-05,
`[snippet]` seen only in a search-result excerpt, `[unverified]` model knowledge with no source
found. Nothing in this file was executed — there is no Xcode toolchain on a Linux authoring box.

## 1. The host must be macOS with Xcode

Everything below needs `xcodebuild`, which ships only inside Xcode, which runs only on macOS. There
is no Linux, Docker, or WSL path to a signed `.ipa`. Run all four:

```bash
uname -s                 # must print: Darwin
sw_vers                  # ProductName / ProductVersion / BuildVersion
xcode-select -p          # e.g. /Applications/Xcode.app/Contents/Developer
xcodebuild -version      # e.g. Xcode 16.4 / Build version 16F6
```

Failure modes and what they mean:

| Output | Meaning | Fix |
|---|---|---|
| `uname -s` prints `Linux` | Wrong machine entirely | Move to a macOS runner. Stop; do not attempt workarounds |
| `xcode-select -p` prints `/Library/Developer/CommandLineTools` | Only the Command Line Tools are installed, not Xcode. `xcodebuild -version` will error with `xcode-select: error: tool 'xcodebuild' requires Xcode` `[unverified — exact string]` | Install Xcode from the App Store or an Apple Developer download, then `sudo xcode-select -s /Applications/Xcode.app` |
| Several Xcodes installed | Whichever `xcode-select` points at wins, and it is rarely the one you meant | Pin it: `sudo xcode-select -s /Applications/Xcode_16.4.app`, or per-command `DEVELOPER_DIR=/Applications/Xcode_16.4.app/Contents/Developer xcodebuild …` `[unverified]` |

Pinning the toolchain on CI is not optional. `macos-latest` on GitHub-hosted runners rotates its
default Xcode without warning, and a rotation changes both the SDK you build against and the
`method` vocabulary `-exportArchive` accepts (see `archive-export.md`).

```bash
ls /Applications | grep -i '^Xcode'    # what this runner actually has
xcodebuild -showsdks                   # which iOS SDKs the selected Xcode exposes
```

### If the host is Linux

Say so plainly and stop. The realistic options, in order of preference:

1. **A macOS CI runner.** GitHub Actions `runs-on: macos-latest`, or self-hosted. This is what
   `github-actions.md` is written for.
2. **Xcode Cloud**, which is Apple's own hosted macOS build service and needs no keychain setup at
   all — signing is managed for you.
3. **A Mac on someone's desk**, driven over SSH.

What *can* be done from Linux while waiting: edit the project, write the `ExportOptions.plist`,
write the CI workflow, compute the next build number against the App Store Connect API (plain
HTTPS + JWT), and prepare secrets. None of that produces a signable binary.

## 2. Workspace or project

```bash
ls -d *.xcworkspace *.xcodeproj 2>/dev/null
ls Podfile Package.swift 2>/dev/null
```

Rules `[unverified — standard practice, no primary source read]`:

- A `Podfile` exists, or a `.xcworkspace` exists → build with `-workspace`. Building the `.xcodeproj`
  of a CocoaPods project fails on missing Pods targets.
- `Package.swift` plus a `.xcodeproj` → either works; Xcode resolves SPM dependencies for both.
- Only a bare `.xcodeproj` → `-project`.
- A `.xcworkspace` **inside** a `.xcodeproj` (`MyApp.xcodeproj/project.xcworkspace`) is Xcode's
  internal one. Never pass it to `-workspace`.

## 3. Schemes and configurations

```bash
xcodebuild -list -json -workspace MyApp.xcworkspace
# or
xcodebuild -list -json -project MyApp.xcodeproj
```

Returns `{"workspace":{"name":…,"schemes":[…]}}` or
`{"project":{"name":…,"targets":[…],"configurations":[…],"schemes":[…]}}`. `[unverified — shape is
model knowledge; run it and read the real output rather than assuming keys]`

Two things to check before going further:

- **The scheme must be shared.** Only schemes under
  `MyApp.xcodeproj/xcshareddata/xcschemes/*.xcscheme` (or the workspace equivalent) are in git;
  user schemes under `xcuserdata/` are not, so CI sees a project with no schemes at all. Symptom:
  `xcodebuild: error: The workspace "MyApp" does not contain a scheme named "MyApp".` `[unverified]`
  Fix in Xcode: Product → Scheme → Manage Schemes → tick *Shared*, and commit the file.
- **The scheme's Archive action must use the Release configuration.** Read it from the `.xcscheme`
  XML: `<ArchiveAction buildConfiguration="Release">`. A scheme archiving `Debug` produces a build
  that signs fine and behaves wrong.

```bash
grep -o 'buildConfiguration = "[^"]*"' \
  MyApp.xcodeproj/xcshareddata/xcschemes/MyApp.xcscheme
```

## 4. Build settings — the resolved truth

The project file is not the answer; `.xcconfig` files, target overrides and command-line arguments
all layer on top. Ask xcodebuild what it actually resolved to:

```bash
xcodebuild -showBuildSettings \
  -workspace MyApp.xcworkspace \
  -scheme MyApp \
  -configuration Release \
  -destination 'generic/platform=iOS' \
  -json > /tmp/buildsettings.json
```

Then pull the ones that decide whether the build is signable and uploadable:

```bash
python3 - <<'PY' < /tmp/buildsettings.json
import json, sys
keys = ["PRODUCT_BUNDLE_IDENTIFIER","PRODUCT_NAME","DEVELOPMENT_TEAM","CODE_SIGN_STYLE",
        "CODE_SIGN_IDENTITY","PROVISIONING_PROFILE_SPECIFIER","CODE_SIGN_ENTITLEMENTS",
        "MARKETING_VERSION","CURRENT_PROJECT_VERSION","IPHONEOS_DEPLOYMENT_TARGET",
        "TARGETED_DEVICE_FAMILY","SDKROOT","SWIFT_VERSION","INFOPLIST_FILE",
        "DEBUG_INFORMATION_FORMAT","ENABLE_USER_SCRIPT_SANDBOXING"]
for entry in json.load(sys.stdin):
    print("==", entry.get("target") or entry.get("action"))
    bs = entry["buildSettings"]
    for k in keys:
        if k in bs:
            print(f"  {k} = {bs[k]}")
PY
```

The non-JSON form works too and is easier to eyeball for one value:

```bash
xcodebuild -showBuildSettings … 2>/dev/null | grep -E ' (PRODUCT_BUNDLE_IDENTIFIER|DEVELOPMENT_TEAM|CODE_SIGN_STYLE) '
```

What each one tells you:

| Setting | Why it matters |
|---|---|
| `PRODUCT_BUNDLE_IDENTIFIER` | Must match the App ID in the provisioning profile and the app record in App Store Connect, exactly. Mismatch is a hard export failure |
| `DEVELOPMENT_TEAM` | The 10-character Team ID. Blank here means the project relies on whatever account Xcode is signed in with — which on CI is none |
| `CODE_SIGN_STYLE` | `Automatic` or `Manual`. Decides which half of `signing-concepts.md` applies |
| `PROVISIONING_PROFILE_SPECIFIER` | Manual signing only. The profile *name*, e.g. `match AppStore com.example.myapp` |
| `CODE_SIGN_ENTITLEMENTS` | Path to the `.entitlements` file. Every entitlement in it must be in the profile |
| `MARKETING_VERSION` / `CURRENT_PROJECT_VERSION` | See `versioning.md`. If these are absent, the values live directly in Info.plist instead |
| `DEBUG_INFORMATION_FORMAT` | Must be `dwarf-with-dsym` for Release, or the archive carries no dSYMs and crash reports stay unsymbolicated |
| `TARGETED_DEVICE_FAMILY` | `1` iPhone, `2` iPad, `1,2` universal. Drives which screenshot slots App Store Connect demands |

`ENABLE_USER_SCRIPT_SANDBOXING = YES` breaks run-script build phases that touch files outside their
declared inputs/outputs — a common cause of a build that works locally and fails in a clean CI
checkout. `[unverified]`

## 5. Enumerate every embedded bundle

Under manual signing, **each** embedded bundle needs its own provisioning profile entry in
`ExportOptions.plist`, and each needs its version and build number bumped in lockstep with the app.
Missing one is the single most common export failure on a project with a widget.

From the project, before building:

```bash
xcodebuild -list -json -project MyApp.xcodeproj | python3 -c \
  'import json,sys; print("\n".join(json.load(sys.stdin)["project"]["targets"]))'
```

From an archive, after building — this is the authoritative list because it is what will actually
be signed:

```bash
ARCHIVE=build/MyApp.xcarchive
APP="$ARCHIVE/Products/Applications/MyApp.app"

ls "$APP/PlugIns"      2>/dev/null   # app extensions: widgets, share, notification service
ls "$APP/Watch"        2>/dev/null   # watchOS app (which has its own PlugIns/)
ls "$APP/AppClips"     2>/dev/null   # App Clip
ls "$APP/Frameworks"   2>/dev/null   # embedded frameworks — signed, but no profile of their own

# Every bundle identifier in the archive, one per line
find "$APP" -name Info.plist -not -path '*/Frameworks/*' -exec \
  /usr/libexec/PlistBuddy -c 'Print :CFBundleIdentifier' {} \; 2>/dev/null
```

`[unverified]` for the directory layout — it is stable across many Xcode releases but was not read
from a primary source this session.

## 6. Resolve dependencies before archiving

```bash
xcodebuild -resolvePackageDependencies \
  -workspace MyApp.xcworkspace -scheme MyApp \
  -clonedSourcePackagesDirPath "$PWD/.spm-cache"
```

Doing this as its own step makes a dependency-resolution failure legible instead of burying it in
archive output, and `-clonedSourcePackagesDirPath` gives CI something cacheable. `[unverified]`

## 7. What to report back

Before touching signing, state: host OS and version, selected Xcode and build, workspace-or-project,
scheme, archive configuration, bundle identifier, team ID, signing style, current
version/build, and the full list of embedded bundle identifiers. Every later decision depends on
those, and getting one wrong costs a full archive cycle to discover.
