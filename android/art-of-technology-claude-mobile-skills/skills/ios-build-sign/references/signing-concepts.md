# Signing concepts — certificates, profiles, entitlements, signing style

Confidence legend: `[verified]` read from a primary source on 2026-08-05, `[snippet]` search-result
excerpt only, `[unverified]` model knowledge with no source found. **The certificate table in §1 is
verified from Apple. The provisioning-profile table in §2 is not** — Apple's
`/help/account/reference/provisioning-profile-types/` returns 404 and no replacement page was found.

## 1. Certificates

`[verified: https://developer.apple.com/help/account/reference/certificate-types/]`

| Certificate | Purpose | Limit |
|---|---|---|
| **Apple Development** | Run an iOS/iPadOS/macOS/tvOS/visionOS/watchOS app on devices and use certain app services during development | Belongs to an individual; the name includes the computer name, e.g. `Gita Kumar (Work Mac)` |
| **Apple Distribution** | Distribute your app on designated devices for testing **or submit it to App Store Connect** | **One per team** |
| iOS Development | Legacy — Xcode 11 and earlier | Individual |
| iOS Distribution | Legacy — Xcode 11 and earlier | One per team |
| Developer ID Application | Sign a Mac app for distribution **outside** the Mac App Store | Multiple allowed |
| Mac App Distribution / Mac Installer Distribution / Developer ID Installer | macOS-only | One per team |

Three consequences that shape everything else:

1. **App Store and TestFlight need `Apple Distribution`.** Nothing else works. An `Apple
   Development` certificate produces a build that installs on registered devices and is rejected by
   App Store Connect.
2. **There is one Apple Distribution certificate per team, and only the Account Holder or an Admin
   can create it** `[verified: same page]`. This is the reason `fastlane match` exists — the whole
   team has to share one private key, and the certificate is a scarce resource. It is also why
   "just click Revoke and make a new one" breaks every other machine and CI runner on the team.
3. A certificate is only half of the credential. **The private key is the other half**, it lives in
   a keychain, and it is *not* recoverable from the Developer Portal. A `.cer` downloaded from the
   portal without the matching private key cannot sign anything. Export both together as a `.p12`.

Inspect what a machine can actually sign with:

```bash
security find-identity -v -p codesigning
```

Each line is `<n>) <SHA-1 hash> "Apple Distribution: My Company (ABCDE12345)"`. The parenthesised
value is the Team ID. Zero valid identities is the correct diagnosis for most "Command CodeSign
failed" reports.

## 2. Provisioning profiles

**Everything in this section is `[unverified]`.** Apple's reference page 404s. It matches
long-standing behaviour and the fastlane source, but treat specifics as needing confirmation.

| Profile type | Pairs with | Use |
|---|---|---|
| iOS App Development | Apple Development | Run on registered development devices |
| Ad Hoc | Apple Distribution | Run on up to 100 registered devices per year, no store |
| **App Store** | **Apple Distribution** | **Upload to App Store Connect / TestFlight** |
| In House (Enterprise) | Apple Distribution (Enterprise program) | Internal enterprise distribution |
| Developer ID | Developer ID Application | macOS outside the store |

A profile is a signed plist that binds together:

- an **App ID** — either explicit (`com.example.myapp`) or a wildcard (`com.example.*`)
- the **entitlements** the App ID is allowed to claim
- the **certificates** whose signatures the profile will accept
- for development and ad-hoc profiles only, a **list of device UDIDs**

An **App Store profile contains no device list** — that is the structural difference, and it is why
an App Store build will not launch from Xcode onto your desk phone.

Profiles expire after **1 year**. An expired profile is an immediate build failure, and it expires
on a date nobody has written down. Automatic signing and `match` both exist partly to make this a
non-event.

Installed profiles live at:

```
~/Library/Developer/Xcode/UserData/Provisioning Profiles/*.mobileprovision   # Xcode 16+
~/Library/MobileDevice/Provisioning Profiles/*.mobileprovision               # older Xcode
```

Install one by copying it into that directory named after its UUID. Both paths are `[unverified]`;
on CI, write to both — it costs nothing and survives an Xcode upgrade.

Read a profile without installing it (they are CMS-signed plists, so `plutil` alone fails):

```bash
security cms -D -i profile.mobileprovision                              # full plist to stdout
security cms -D -i profile.mobileprovision | plutil -extract UUID       raw -
security cms -D -i profile.mobileprovision | plutil -extract Name       raw -
security cms -D -i profile.mobileprovision | plutil -extract ExpirationDate raw -
security cms -D -i profile.mobileprovision | plutil -p - | grep -A20 Entitlements
```

## 3. What `codesign` actually does and checks

`[unverified]` — no primary source read this session.

Signing an app bundle:

1. Hashes every file in the bundle into a **code directory**, stored in `_CodeSignature/CodeResources`.
2. Records the **designated requirement** — the rule a verifier applies to decide whether a
   signature is acceptable (typically: signed by a leaf certificate with this Team ID, chaining to
   an Apple root).
3. Embeds the **entitlements** as a signed blob inside the binary.
4. Signs the code directory with the private key of the chosen identity.

Verification therefore checks four independent things, and each fails differently:

| Check | Fails when | Typical symptom |
|---|---|---|
| Resource hashes match | Anything in the bundle was modified after signing — including a script that copies a file in | `code object is not signed at all` / `a sealed resource is missing or invalid` |
| Certificate chain is valid and untampered | Certificate expired, revoked, or its issuing intermediate is missing from the keychain | `errSecInternalComponent`, or `unable to build chain to self-signed root` |
| Entitlements are a subset of the profile's | The `.entitlements` file claims something the App ID is not provisioned for | `Provisioning profile "X" doesn't include the <name> entitlement` |
| Team ID and bundle ID match the profile | Wrong profile installed, or bundle ID changed | `doesn't match the bundle identifier` / `doesn't include signing certificate` |

The verification commands themselves are in `verification.md`.

## 4. Entitlements

An entitlement is a capability the app claims. It appears in **three** places, and all three must
agree or the build fails at signing or the feature fails silently at runtime:

1. The target's `.entitlements` file (`CODE_SIGN_ENTITLEMENTS` build setting) — what the code claims.
2. The **App ID configuration** in the Developer Portal — what Apple has authorised.
3. The **provisioning profile** — the snapshot of (2) taken when the profile was generated.

The ordering matters: enabling a capability in the portal does **not** update profiles that already
exist. After adding push notifications, App Groups, HealthKit, or anything else, the existing
profile is stale and must be regenerated — that is `fastlane match --force`, or Xcode's automatic
signing doing it for you, or a manual regenerate in the portal.

Read the entitlements a built app actually carries:

```bash
codesign -d --entitlements :- build/export/Payload/MyApp.app
```

Read the ones the profile permits:

```bash
security cms -D -i build/export/Payload/MyApp.app/embedded.mobileprovision \
  | plutil -p - | sed -n '/Entitlements/,/^  }/p'
```

The first must be a subset of the second. Common entitlements that need portal configuration:
`aps-environment`, `com.apple.developer.associated-domains`,
`com.apple.security.application-groups`, `com.apple.developer.healthkit`,
`com.apple.developer.in-app-payments` (Apple Pay — **not** In-App Purchase),
`com.apple.developer.icloud-container-identifiers`. `[unverified]`

`get-task-allow` is the odd one out: it must be **true** for development builds (so the debugger can
attach) and **false** for distribution builds. It is set by the profile type, not by you. An App
Store upload rejected with *"Invalid Provisioning Profile. The provisioning profile included in the
bundle ... is invalid"* is frequently a development profile that left `get-task-allow` true.
`[unverified]`

## 5. Automatic vs manual signing

| | Automatic (`CODE_SIGN_STYLE=Automatic`) | Manual (`CODE_SIGN_STYLE=Manual`) |
|---|---|---|
| Who picks the profile | Xcode | You, via `PROVISIONING_PROFILE_SPECIFIER` and `ExportOptions.plist` |
| Creates missing profiles | Yes, if allowed to reach Apple | No |
| Works on a headless runner | Only with `-allowProvisioningUpdates` **and** the `-authenticationKey*` trio | Yes, given the profile and the private key |
| Failure mode | Silent mutation of shared team state | Loud, immediate, and specific |
| Reproducible | No — the profile can change between builds | Yes |

Automatic signing on CI is possible and Apple supports it, but note what it is permitted to do: it
creates and updates App IDs, certificates and provisioning profiles on your team's behalf
`[snippet — quoting the `xcodebuild` man page for `-allowProvisioningUpdates`]`. On a team that
already has its one Apple Distribution certificate in use, that is a shared resource being touched
by a robot.

**Use manual signing for release builds.** fastlane's own recommendation is automatic for
development configurations and manual for release, sequenced as
`sync_code_signing` → `disable_automatic_code_signing` → `build_app` →
`enable_automatic_code_signing` `[verified:
https://raw.githubusercontent.com/fastlane/docs/master/docs/codesigning/getting-started.md]`.

Override the project's choice from the command line without editing `project.pbxproj`
`[unverified]`:

```bash
xcodebuild … archive \
  CODE_SIGN_STYLE=Manual \
  DEVELOPMENT_TEAM=ABCDE12345 \
  CODE_SIGN_IDENTITY="Apple Distribution" \
  PROVISIONING_PROFILE_SPECIFIER="match AppStore com.example.myapp"
```

This only reaches targets in the scheme that do not override it themselves, and it applies the
*same* specifier to every target — which is wrong the moment there is an extension. For anything
with extensions, set the profiles per bundle ID in `ExportOptions.plist` instead
(`archive-export.md` §4).

## 6. Getting the credentials onto a machine

Three routes, in descending order of how well they scale:

1. **`fastlane match`** — encrypted certificates and profiles in a shared git repo or S3 bucket, one
   command to sync. See `match.md`. The cost of entry is that setting it up requires revoking your
   existing certificates `[verified: fastlane codesigning/getting-started.md]`.
2. **`fastlane cert` + `fastlane sigh`** — `cert` ensures a valid certificate and its private key are
   installed locally; `sigh` ensures a valid provisioning profile matching that certificate is
   installed locally `[verified: same]`. No shared storage, no revocation required. The right
   choice when you cannot revoke.
3. **Manual `.p12` + `.mobileprovision` in CI secrets** — export the identity from a Mac's Keychain
   Access as a `.p12`, base64 it into a secret, import it into a temporary keychain at build time.
   See `ci-keychain.md`. Simplest to understand, worst to rotate: every runner and every developer
   has to be updated by hand when the certificate expires.

Whichever you pick, the private key material must never enter the repository. This plugin's
`.gitignore` already blocks `*.p12`, `*.cer`, `*.mobileprovision`, `*.p8` and `AuthKey_*.p8` — but
that stops a commit, not a leak. A `.p12` sitting in a working tree on a shared machine is still a
distribution identity sitting on a shared machine.
