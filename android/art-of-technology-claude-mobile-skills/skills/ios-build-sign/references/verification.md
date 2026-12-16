# Verification before upload

Confidence legend: `[verified]` read from a primary source on 2026-08-05, `[snippet]` search-result
excerpt only, `[unverified]` model knowledge. **The commands in this file are `[unverified]`** —
standard `codesign`/`security` usage, but nothing was executed during research and Apple's
`codesign` man page was not reachable. Expected output shapes are illustrative.

Every check below runs in seconds. The upload it protects takes minutes and the review it protects
takes a day. Run them all, every time.

## 0. Unpack

An `.ipa` is a zip with `Payload/<AppName>.app` inside.

```bash
cd build/export
rm -rf _verify && mkdir _verify
unzip -q MyApp.ipa -d _verify
APP="$(echo _verify/Payload/*.app)"
echo "$APP"
```

Everything below operates on `$APP`.

## 1. Signing identity

```bash
codesign -dv --verbose=4 "$APP"
```

Output goes to **stderr**, so pipe with `2>&1` if you are grepping it. Expected shape:

```
Executable=/…/Payload/MyApp.app/MyApp
Identifier=com.example.myapp
Format=app bundle with Mach-O thin (arm64)
CodeDirectory v=20500 size=… flags=0x0(none) hashes=…+7 location=embedded
Signature size=…
Authority=Apple Distribution: My Company (ABCDE12345)
Authority=Apple Worldwide Developer Relations Certification Authority
Authority=Apple Root CA
TeamIdentifier=ABCDE12345
Sealed Resources version=2 rules=… files=…
```

What must be true:

| Line | Requirement |
|---|---|
| `Identifier=` | Exactly the bundle ID of the App Store Connect app record |
| `Authority=` (first) | **`Apple Distribution: …`**. `Apple Development:` means the wrong identity was used and the upload will be rejected |
| `Authority=` (chain) | Three lines, ending at `Apple Root CA`. A truncated chain means a missing intermediate in the keychain |
| `TeamIdentifier=` | Your 10-character Team ID, not `not set` |
| `flags=` | `0x0(none)` for a distribution build. `adhoc` means it was signed with no identity at all |

Then verify the seal is intact:

```bash
codesign --verify --deep --strict --verbose=2 "$APP"
```

Silence plus exit status 0 is a pass. `--deep` walks nested bundles, which is what catches an
extension that was signed with a different identity than the host app.

## 2. Embedded provisioning profile

```bash
security cms -D -i "$APP/embedded.mobileprovision" > /tmp/profile.plist
plutil -p /tmp/profile.plist | head -40
```

Extract the fields that decide acceptance:

```bash
for k in Name UUID TeamIdentifier ExpirationDate; do
  printf '%-16s ' "$k"
  plutil -extract "$k" raw -o - /tmp/profile.plist 2>/dev/null || echo '(array — see below)'
done
plutil -extract Entitlements.application-identifier raw -o - /tmp/profile.plist
plutil -extract ProvisionedDevices raw -o - /tmp/profile.plist 2>/dev/null \
  && echo "WARNING: this profile has a device list — it is NOT an App Store profile"
```

What must be true:

- **`ExpirationDate` is in the future**, with enough margin that the build is not signed by a profile
  that dies before review finishes.
- **No `ProvisionedDevices` key.** An App Store profile carries no device list; the presence of one
  means this is a development or ad-hoc profile.
- `Entitlements.application-identifier` is `<TEAMID>.<bundle-id>` with **no wildcard**. A wildcard
  App ID cannot carry push notifications, App Groups, or In-App Purchase.
- `Entitlements.get-task-allow` is **false**. True means a development profile, and the upload is
  rejected as an invalid provisioning profile.

```bash
plutil -extract Entitlements.get-task-allow raw -o - /tmp/profile.plist    # expect: false
```

## 3. Entitlements actually baked into the binary

```bash
codesign -d --entitlements :- "$APP" 2>/dev/null | plutil -p -
```

Compare against what the profile permits:

```bash
plutil -p /tmp/profile.plist | sed -n '/"Entitlements" =>/,/^  }/p'
```

**The binary's entitlements must be a subset of the profile's.** A superset is exactly the
"doesn't include the … entitlement" failure, and it is better to find it here than in the export
log. Things to look at specifically:

- `aps-environment` must be `production` for an App Store build, not `development`.
- `com.apple.security.application-groups` must list the same groups the extensions expect.
- `com.apple.developer.associated-domains` entries must not have a `?mode=developer` suffix.

`[unverified]` for all three specifics.

## 4. Bundle identifier and versions

```bash
PLIST="$APP/Info.plist"
for k in CFBundleIdentifier CFBundleShortVersionString CFBundleVersion \
         MinimumOSVersion UIDeviceFamily; do
  printf '%-30s ' "$k"
  /usr/libexec/PlistBuddy -c "Print :$k" "$PLIST" 2>/dev/null || echo '(absent)'
done
```

Cross-check three ways — they must all agree, and a mismatch between any two is a rejected upload:

1. `CFBundleIdentifier` here
2. `Identifier=` from `codesign -dv` in §1
3. `application-identifier` in the profile from §2

Then confirm `CFBundleVersion` is **strictly greater** than the highest build already uploaded for
this `CFBundleShortVersionString` (`versioning.md` §2).

### Every embedded bundle, not just the app

This is the check people skip, and extensions are where mismatches live:

```bash
find "$APP" -name Info.plist -not -path '*/Frameworks/*' | while read -r p; do
  id=$(/usr/libexec/PlistBuddy -c 'Print :CFBundleIdentifier' "$p" 2>/dev/null) || continue
  sv=$(/usr/libexec/PlistBuddy -c 'Print :CFBundleShortVersionString' "$p" 2>/dev/null)
  bv=$(/usr/libexec/PlistBuddy -c 'Print :CFBundleVersion' "$p" 2>/dev/null)
  printf '%-50s %s (%s)\n' "$id" "$sv" "$bv"
done
```

Every line must show the **same** version and build number. A widget one build behind the host app
is rejected at upload.

Each embedded bundle also carries its own signature and its own profile:

```bash
for b in "$APP"/PlugIns/*.appex "$APP"/Watch/*.app; do
  [ -e "$b" ] || continue
  echo "=== $b"
  codesign -dv --verbose=2 "$b" 2>&1 | grep -E 'Identifier=|Authority=|TeamIdentifier='
  security cms -D -i "$b/embedded.mobileprovision" 2>/dev/null | plutil -extract Name raw -
done
```

## 5. Symbols

dSYMs do not travel inside the `.ipa`. They are in the **archive**:

```bash
ls -la build/MyApp.xcarchive/dSYMs/
```

Confirm there is a `.dSYM` for the app and for each embedded binary, and that the UUIDs match the
shipped binaries:

```bash
dwarfdump --uuid "$APP/MyApp"
dwarfdump --uuid build/MyApp.xcarchive/dSYMs/MyApp.app.dSYM
```

The UUIDs must be identical. A mismatch means the dSYM belongs to a different build and every crash
report for this one is unsymbolicatable.

If `dSYMs/` is empty, `DEBUG_INFORMATION_FORMAT` was not `dwarf-with-dsym` for the Release
configuration (`discovery.md` §4). Fix it and rebuild — there is no way to recover symbols after
the fact.

`uploadSymbols` in `ExportOptions.plist` controls whether symbols are bundled for App Store Connect;
keep it `true`. Independently, **archive the `dSYMs/` directory as a CI artifact.** Crash
symbolication and third-party crash reporters need it, and the runner is deleted at the end of the
job.

## 6. Architecture and deployment target

```bash
lipo -info "$APP/MyApp"        # expect: arm64  (arm64 arm64e on some projects)
```

`x86_64` in that output means a simulator build got packaged. `MinimumOSVersion` from §4 should
match the `IPHONEOS_DEPLOYMENT_TARGET` you expect.

## 7. Size

```bash
ls -lh build/export/MyApp.ipa
du -sh "$APP"
```

The `.ipa` is compressed; the App Store's uncompressed and per-architecture limits are what matter
for delivery, and App Store Connect reports them after processing. Record the on-disk size in the
handoff so an unexpected jump is visible.

## 8. One-shot script

```bash
#!/usr/bin/env bash
set -euo pipefail
IPA="${1:?usage: verify.sh path/to/MyApp.ipa}"
WORK="$(mktemp -d)"; trap 'rm -rf "$WORK"' EXIT
unzip -q "$IPA" -d "$WORK"
APP="$(echo "$WORK"/Payload/*.app)"

echo "== identity"
codesign -dv --verbose=4 "$APP" 2>&1 | grep -E 'Identifier=|Authority=|TeamIdentifier=|flags='
echo "== seal"
codesign --verify --deep --strict "$APP" && echo "OK"
echo "== profile"
security cms -D -i "$APP/embedded.mobileprovision" > "$WORK/p.plist"
plutil -extract Name           raw -o - "$WORK/p.plist"
plutil -extract ExpirationDate raw -o - "$WORK/p.plist"
plutil -extract Entitlements.get-task-allow raw -o - "$WORK/p.plist"
plutil -extract ProvisionedDevices raw -o - "$WORK/p.plist" >/dev/null 2>&1 \
  && echo "FAIL: device list present — not an App Store profile"
echo "== bundles"
find "$APP" -name Info.plist -not -path '*/Frameworks/*' | while read -r p; do
  /usr/libexec/PlistBuddy -c 'Print :CFBundleIdentifier' "$p" 2>/dev/null | tr -d '\n'
  printf ' '
  /usr/libexec/PlistBuddy -c 'Print :CFBundleVersion' "$p" 2>/dev/null
done
echo "== arch"
lipo -info "$APP/$(/usr/libexec/PlistBuddy -c 'Print :CFBundleExecutable' "$APP/Info.plist")"
```

## 9. Pass criteria

Do not hand an `.ipa` to `app-store-publish` unless all of these hold:

- [ ] `Authority=Apple Distribution: <Company> (<TEAMID>)`
- [ ] `codesign --verify --deep --strict` exits 0
- [ ] Embedded profile has no `ProvisionedDevices` and expires comfortably in the future
- [ ] `get-task-allow` is false; `aps-environment` (if present) is `production`
- [ ] Bundle ID identical in Info.plist, codesign output, and the profile's `application-identifier`
- [ ] Every embedded bundle carries the same version and build number, signed by the same team
- [ ] Build number strictly greater than the last upload for this version
- [ ] `lipo -info` shows only device architectures
- [ ] dSYM UUIDs match the shipped binaries, and `dSYMs/` is archived

Report the actual values, not "verified". A signing report without an `Authority=` line quoted from
the build is not a verification.
