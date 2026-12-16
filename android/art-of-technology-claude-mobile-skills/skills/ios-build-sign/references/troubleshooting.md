# Troubleshooting

Match the error text, apply the fix, then re-verify per `verification.md`. **Change one thing per
attempt.** Code-signing failures cascade — three simultaneous changes turn one diagnosable problem
into an unfalsifiable mess.

Confidence: the error strings below are `[unverified]` reconstructions. Xcode's wording shifts
between releases. Match on the distinctive noun phrase, not on the whole sentence.

## The five-command triage

Before reading the table, run these. They resolve most reports on their own.

```bash
# 1. Is there an identity at all, and is it a distribution one?
security find-identity -v -p codesigning

# 2. What does xcodebuild think it resolved to?
xcodebuild -showBuildSettings -workspace MyApp.xcworkspace -scheme MyApp \
  -configuration Release -destination 'generic/platform=iOS' 2>/dev/null \
  | grep -E ' (PRODUCT_BUNDLE_IDENTIFIER|DEVELOPMENT_TEAM|CODE_SIGN_STYLE|CODE_SIGN_IDENTITY|PROVISIONING_PROFILE_SPECIFIER) '

# 3. Which profiles are installed, and what do they cover?
for p in ~/Library/MobileDevice/Provisioning\ Profiles/*.mobileprovision \
         ~/Library/Developer/Xcode/UserData/Provisioning\ Profiles/*.mobileprovision; do
  [ -e "$p" ] || continue
  printf '%s | ' "$(security cms -D -i "$p" | plutil -extract Name raw -)"
  security cms -D -i "$p" | plutil -extract Entitlements.application-identifier raw -
done

# 4. Which Xcode, and what method values does it accept?
xcodebuild -version && xcodebuild -help | grep -A6 -i 'method'

# 5. What did the export actually do?
cat build/export/Packaging.log
```

## Error table

| Error (as it appears) | Cause | Fix |
|---|---|---|
| *"No profiles for 'com.example.myapp' were found: Xcode couldn't find any iOS App Store provisioning profiles matching 'com.example.myapp'."* | No installed profile whose App ID matches this bundle ID **for this profile type**. On CI, usually the profile was never installed, or it was installed for the host app but not for an extension. | Run triage 3 and compare the `application-identifier` values against triage 2's `PRODUCT_BUNDLE_IDENTIFIER` — including every embedded bundle from `discovery.md` §5. Install the missing profile (`ci-keychain.md` §3) or run `fastlane match appstore`. If you intend Xcode to create it, add `-allowProvisioningUpdates` **plus** the `-authenticationKey*` trio; without the trio it cannot reach Apple and reports this instead. |
| *"Command CodeSign failed with a nonzero exit code"* | A wrapper message, never the cause. Xcode prints the real reason a few lines above it. | Scroll up in the raw log — not the `xcbeautify` output, which drops it — and look for `errSecInternalComponent`, `no identity found`, `resource fork`, or an entitlement complaint. Then match *that* row. If the log is gone, rebuild with `2>&1 \| tee build/archive.log` and read the file. |
| `errSecInternalComponent` | The keychain will not release the private key to `codesign`. On CI: `set-key-partition-list` was not run, or the keychain re-locked mid-build, or the keychain is not on the search list. | Run the full sequence in `ci-keychain.md` §2, in order. The two lines that are almost always the missing ones: `security set-key-partition-list -S apple-tool:,apple:,codesign: -s -k "$PW" "$KEYCHAIN"` and `security set-keychain-settings -lut 21600 "$KEYCHAIN"`. Locally, the cause is usually a login keychain that locked — `security unlock-keychain`. |
| Build hangs with no output until the job times out | Same root cause as `errSecInternalComponent`, expressed as a blocking GUI password prompt on a machine with no GUI. | Identical fix. If a build ever hangs at the signing step on CI, do not add a timeout — add `set-key-partition-list`. |
| *"User interaction is not allowed."* | The keychain is locked and something tried to prompt. | `security unlock-keychain -p "$KEYCHAIN_PASSWORD" "$KEYCHAIN"` immediately before the build, and set `-lut 21600` so it does not re-lock. |
| Keychain locked partway through a long archive; early targets sign, later ones fail | The default keychain idle timeout is shorter than the build. | `security set-keychain-settings -lut 21600 "$KEYCHAIN"`. Do not "fix" it by making the build faster. |
| *"No signing certificate 'iOS Distribution' found"* / `security find-identity` returns `0 valid identities found` | The `.p12` never imported, imported into a keychain that is not on the search list, or contains a certificate with no private key. | Re-run `security import` and then `security find-identity -v -p codesigning "$KEYCHAIN"` in the same step. If it lists nothing, the `.p12` is certificate-only: re-export from Keychain Access selecting **both** the certificate and the key beneath it (`ci-keychain.md` §5). Also check `security list-keychains` still contains the user keychains — dropping them removes Apple's intermediates. |
| *"Provisioning profile 'X' doesn't include signing certificate 'Apple Distribution: … (ABCDE12345)'"* | The installed profile was generated against a different distribution certificate — commonly one that was revoked and recreated. | Regenerate the profile against the current certificate: `fastlane match appstore --force`, or regenerate in the Developer Portal and reinstall. Do not revoke the certificate to match the profile; it is the scarcer resource. |
| *"Signing for 'MyAppWidgetExtension' requires a development team"* / the same for a watch app | An embedded target has no `DEVELOPMENT_TEAM`. A `DEVELOPMENT_TEAM=…` on the command line reaches targets that do not override it, and extensions often do. | Set the team on every target in the project, or pass profiles per bundle ID in `ExportOptions.plist` (`archive-export.md` §4). Enumerate the targets first — `discovery.md` §5. |
| Wrong team ID: build signs, upload rejected, or `codesign -dv` shows a `TeamIdentifier` you do not recognise | Several teams are visible to this Apple account and Xcode picked one, or `DEVELOPMENT_TEAM` is empty and `teamID` is absent from `ExportOptions.plist`. | Set `DEVELOPMENT_TEAM` explicitly on the archive **and** `teamID` in `ExportOptions.plist`. Confirm with `codesign -dv --verbose=4` — the `TeamIdentifier=` line and the Team ID in the `Authority=Apple Distribution: …` line must both be the one you expect. |
| *"The provisioning profile … doesn't match the bundle identifier 'com.example.myapp'"* / *"…is not eligible for this bundle identifier"* | Bundle ID mismatch between the target and the profile. Frequently a typo, a stale `PRODUCT_BUNDLE_IDENTIFIER` in one build configuration, or an App Store Connect record created under a slightly different ID. | Compare all three places from `verification.md` §4: Info.plist `CFBundleIdentifier`, `codesign -dv` `Identifier=`, and the profile's `application-identifier`. Bundle IDs are case-sensitive and cannot be changed after an app record exists — if the record is wrong, the fix is in App Store Connect, not the project. |
| *"Provisioning profile 'X' doesn't include the com.apple.developer.associated-domains entitlement"* (or `aps-environment`, `application-groups`, `healthkit`, …) | The target's `.entitlements` claims a capability the profile does not carry. Enabling a capability in the Developer Portal does **not** update profiles that already exist. | Enable the capability on the App ID in the portal, then **regenerate** the profile (`fastlane match appstore --force`) and reinstall it. Verify with `verification.md` §3: the binary's entitlements must be a subset of the profile's. If the entitlement was added by mistake, remove it from the `.entitlements` file instead. |
| App Store Connect: *"The bundle version must be higher than the previously uploaded version"* / `ITMS-4238 Redundant Binary Upload` | `CFBundleVersion` has been used before for this `CFBundleShortVersionString` — including for a rejected, expired, or deleted build. | Raise the build number and rebuild. A build number is never reusable. Drive it from App Store Connect or from `github.run_number` rather than by hand — `versioning.md` §4. Rebuilding is unavoidable: the number is inside the signed binary. |
| Upload rejected: *"The value of CFBundleShortVersionString of the extension bundle must match that of its containing app"* | A widget, extension or watch app is on a different version or build than the host. | Pass `MARKETING_VERSION` and `CURRENT_PROJECT_VERSION` on the `xcodebuild` command line so every target in the scheme gets the same values, and confirm each extension's Info.plist actually references `$(CURRENT_PROJECT_VERSION)` rather than a literal. Check with the loop in `verification.md` §4. |
| *"exportArchive: exportOptionsPlist error for key 'method': expected one of {…}"* | The `method` value is not in this Xcode's vocabulary — usually `app-store` on Xcode 15.3+ or `app-store-connect` on an older one. | `xcodebuild -help \| grep -A6 -i method` and use a value from that list. Do not copy one from documentation, including this plugin's. See `archive-export.md` §3. |
| Export succeeds but produces no `.ipa`, or `DistributionSummary.plist` shows a bundle you did not expect | `method` fell back to its default (`debugging`), or `destination` was `upload`. | Set `method` explicitly and `destination` to `export`. Read `build/export/Packaging.log`. |
| *"Archive does not contain a single-bundle app"* on export | The scheme archived a framework or library target, or several apps. | Archive the app scheme, not an aggregate or framework scheme. Check the scheme's Archive action (`discovery.md` §3). |
| `codesign -dv` shows `Authority=Apple Development: …` on a build meant for the App Store | A development identity or a development profile was used. | Set `CODE_SIGN_IDENTITY="Apple Distribution"` and use an App Store profile. `verification.md` §1 catches this in one command — run it before every upload. |
| Upload rejected: *"Invalid Provisioning Profile … get-task-allow"* | A development profile leaked into a distribution build; `get-task-allow` is true. | Check with `plutil -extract Entitlements.get-task-allow raw -o - profile.plist`. Expect `false`. Re-export with the App Store profile. |
| `xcodebuild: error: The workspace 'MyApp' does not contain a scheme named 'MyApp'` | The scheme is not shared, so it is in `xcuserdata/` and not in git. | Xcode → Product → Scheme → Manage Schemes → tick *Shared*, and commit `xcshareddata/xcschemes/MyApp.xcscheme`. |
| `xcode-select: error: tool 'xcodebuild' requires Xcode` | Only the Command Line Tools are installed, or `xcode-select` points at them. | `sudo xcode-select -s /Applications/Xcode.app`. If Xcode is not installed, install it — the CLT alone cannot archive. |
| Everything worked yesterday, nothing changed, signing now fails on CI | `macos-latest` rotated its default Xcode, or a profile or certificate expired. | `xcodebuild -version` in the log and compare with a passing run. Pin `xcode-select -s /Applications/Xcode_16.4.app`. Then check the profile's `ExpirationDate` — profiles last a year and expire on a date nobody wrote down. |
| `Provisioning profile … has expired` | Exactly what it says. | Regenerate and reinstall. If you hit this more than once, that is the argument for `match` or automatic signing. |
| The `.p12` or `.p8` decodes to a corrupt file; `security import` fails with a parse error | Base64 was line-wrapped. | Re-encode with `base64 -w0` (Linux) or `base64 -i … \| tr -d '\n'` (macOS), reset the secret, and validate immediately after decoding. |
| Build passes locally, fails on a clean CI checkout with a run-script phase error | `ENABLE_USER_SCRIPT_SANDBOXING = YES` and a script touches files outside its declared inputs and outputs. | Declare the inputs and outputs on the build phase. Turning the setting off works and is the wrong fix. |
| CI green but the uploaded artifact is empty | `upload-artifact` matched nothing — renamed output path, or the export step wrote elsewhere. | `if-no-files-found: error` on every artifact upload, and `ls -lh build/export` before the upload step. |

## When the error is not in this table

1. Read `build/export/Packaging.log` and the **raw** `xcodebuild` log, not the beautified output.
   Formatters drop the line you need.
2. Re-run the export alone against the existing archive. It takes seconds and isolates signing from
   compilation.
3. `codesign -dv --verbose=4` on the archive's `.app` **before** export — this tells you whether the
   problem is in the archive or in the export.
4. Check every embedded bundle separately (`verification.md` §4). The host app signing correctly
   tells you nothing about the widget.
5. Reproduce in Xcode's GUI on the same machine once. Xcode's signing editor states the problem in a
   sentence where the command line states it as an exit code.
6. Only then change the project. Most signing failures are environment, not source.
