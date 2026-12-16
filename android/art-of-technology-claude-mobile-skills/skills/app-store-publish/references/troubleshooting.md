# Upload troubleshooting

Confidence marks: `[verified]` = read off a primary vendor source on 2026-08-05. `[snippet]` =
secondary source only. `[unverified]` = not confirmed anywhere.

**About the ITMS codes on this page.** Only `ITMS-90717` (alpha icon) and `ITMS-91053` /
`ITMS-91061` (privacy manifest) appear in this plugin's research material, and even those are
`[snippet]` — well attested in Apple developer forums, not read off an Apple documentation page.
Every other code here is `[unverified]`: recalled, plausible, and *not* something to quote back to a
user as fact. **Match on the message text.** Apple renumbers codes, and the text is what the
rejection email actually contains.

---

## Diagnostic order

1. **Did authentication succeed?** An auth failure at the front of an upload produces errors further
   down that look like binary problems. Prove the key first (see `asc-api-key.md` §5).
2. **Does `--validate-app` pass?** Validation runs the same checks as the upload's front half, but
   does not consume the build number. Never skip it.
3. **Did the upload return success but the build never appear?** That is processing, not upload.
   Wait for the processed email, then read it — the failure reason is in that email and nowhere in
   the UI.
4. **Is the build number spent?** Once a build number has been accepted (even into a build that
   later failed processing) it cannot be reused. Bump and re-upload.
5. Only then look at the binary.

---

## The table

| Symptom / message | Code | Cause | Fix |
|---|---|---|---|
| "Invalid App Store Icon" | `ITMS-90717` `[snippet]` | The 1024×1024 App Store icon carries an alpha channel or transparency | Flatten to opaque RGB. Check with `sips -g hasAlpha icon.png`; re-export without alpha. Apple's current HIG no longer restates the prohibition, but the rejection is real |
| Privacy manifest missing / required-reason API undeclared | `ITMS-91053`, `ITMS-91061` `[snippet]` | No `PrivacyInfo.xcprivacy`, an undeclared required-reason API, or a listed third-party SDK without its own manifest and signature | Add the manifest with an approved reason code; bump the SDK. Enforced since **May 1, 2024**: apps that do not describe required-reason API use "aren't accepted by App Store Connect" `[verified]`. Codes and the SDK list are in the `app-store-review` skill |
| "Missing purpose string in Info.plist" | `ITMS-90683` `[unverified]` | A framework that gates on a permission is linked with no matching `NS…UsageDescription` | Add the exact key the framework requires. Linking is enough to trigger this — the code path does not have to run |
| "The bundle version must be higher than the previously uploaded version" | — | `CFBundleVersion` collides with or trails an existing upload under this `CFBundleShortVersionString` | Bump the build number. Derive it from `app_store_build_number(api_key:)`, not a local counter |
| "The provided entity includes an attribute with a value that has already been used" | — | Same collision, seen through the API rather than altool | As above |
| "Invalid version" / marketing version rejected | `ITMS-90478` `[unverified]` | `CFBundleShortVersionString` is malformed or not greater than the live version | Dotted numerics only, strictly increasing across releases |
| "Unsupported architecture" / "Invalid executable" | `ITMS-90240` `[unverified]` | A simulator slice or a framework built for the wrong platform is embedded | `lipo -info` every Mach-O in `Payload/*.app` and its frameworks; rebuild with `-destination 'generic/platform=iOS'` |
| "Missing required icon file" | `ITMS-90022` / `ITMS-90023` `[unverified]` | The asset catalog is missing a required size, or the App Store icon never made it into the archive | Fill the App Icon set and inspect the **archive**, not the source tree |
| "Invalid Bundle" / "Invalid Code Signing Entitlements" | — | An entitlement in the binary is not in the provisioning profile | `codesign -d --entitlements :- Payload/MyApp.app` and diff against `security cms -D -i embedded.mobileprovision`. This is `ios-build-sign` territory |
| "This bundle is invalid" with no further detail | — | Processing rejected it after upload; detail arrives by email only | Read the email, fix, bump the build number, re-upload |
| Build uploaded, never appears in TestFlight | — | Still processing, or export compliance unanswered | Wait for the processed email; check the build's compliance prompt. Set `ITSAppUsesNonExemptEncryption` in Info.plist so it is never asked |
| Build appears but testers cannot install | — | Export compliance unanswered, or the build was uploaded *TestFlight Internal Only* and added to an external group | Answer compliance; re-upload a normal build if it was internal-only — it cannot be promoted |
| External testers see nothing after distribution | — | First build in that group is in **Beta App Review** | Wait. The trigger is per group, on that group's first build `[verified]` |
| `altool` 401 / "Unable to authenticate" | — | Individual key rather than a team key, wrong issuer id, or the `.p8` is not in a searched directory | Confirm the key is team-scoped; place `AuthKey_<KEYID>.p8` in `~/.appstoreconnect/private_keys/` |
| `altool` hangs, or codesign prompts invisibly on CI | — | Keychain partition list not set after importing the p12 | `security set-key-partition-list -S apple-tool:,apple:,codesign: -s -k "$PW" "$KEYCHAIN"` `[verified]`. Symptom without it: `errSecInternalComponent`. Detail in `ios-build-sign` |
| fastlane: "Neither the MATCH_PASSWORD environment variable nor the local keychain contained a password" | — | match repo passphrase missing | Set `MATCH_PASSWORD` `[verified: match/encryption/openssl.rb]` |
| Upload succeeds from a laptop, fails on CI with a locale error | — | CI image defaults to an ASCII locale and non-ASCII changelog text breaks Ruby tooling | `export LANG=en_US.UTF-8 LC_ALL=en_US.UTF-8` `[verified]` |

---

## Validate first, always

```bash
xcrun altool --validate-app \
  -f build/export/MyApp.ipa -t ios \
  --apiKey "$ASC_KEY_ID" --apiIssuer "$ASC_ISSUER_ID" \
  --output-format xml
```

Validation catches icon, purpose-string, architecture, entitlement, and manifest problems **without
consuming a build number**. It does not catch anything Apple only evaluates during processing
(notably some privacy-manifest checks) or anything App Review does by hand.

Parse the XML rather than the prose form; the human-readable output changes between Xcode releases.

---

## What "the build number is spent" means

A build number that App Store Connect has accepted is permanently associated with that version, even
if the build subsequently failed processing and is invisible in the UI. Re-uploading the same
`CFBundleVersion` will fail. There is no unbind.

Practical consequence for an agent: **never retry an upload without incrementing.** A retry loop
around `altool --upload-app` is a bug, not resilience. If a job must be re-runnable, put the
`app_store_build_number(api_key:) + 1` lookup *inside* the retried scope so each attempt gets a
fresh number.

---

## Getting more detail out of a failure

- `--output-format xml` on altool.
- Transporter, run once by hand — its delivery log is more legible than altool's output.
- The processing email. It is the only place the post-upload rejection reason is written.
- Xcode Organizer → the archive → **Validate App**, which surfaces the same checks with a UI that
  names the offending file.
