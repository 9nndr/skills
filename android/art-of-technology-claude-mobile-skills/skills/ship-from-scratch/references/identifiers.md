# The bundle identifier — choose it once, on day one, and never change it

Research date 2026-08-06. Confidence marks are as declared in `../SKILL.md`.

The app's identifier is the one decision on this list that is genuinely permanent. It is baked into
every signing artifact, both store records, the App Store Connect app, the Play app, push
certificates, IAP product ids, deep-link associations, and every install on every user's device.

**Decide it before the repo exists. Write it in the README. Treat any later request to change it as a
request to start a new app.**

## The two names for one thing

| Platform | Name | Where it lives |
| :--- | :--- | :--- |
| iOS | **bundle identifier** | `PRODUCT_BUNDLE_IDENTIFIER` build setting, read via `xcodebuild -showBuildSettings` `[verified]` |
| Android | **`applicationId`** | `defaultConfig` in the application module's `build.gradle[.kts]` `[verified]` |

Keep them **identical** unless you have a concrete reason not to. It makes every conversation, secret
name, CI variable, log line, and analytics dashboard shorter, and it removes a whole class of
"which app is this" mistakes. There is no technical requirement that they match.

Note the Android subtlety: `applicationId` (the published identity) and the Kotlin/Java package name
are separate things, and AGP does not require them to agree. Set `applicationId` deliberately rather
than inheriting whatever the project template chose.

## Rules

- **Reverse-DNS**, from a domain you actually control: `com.tallyhoo.app`, not `com.example.app` and
  not `myapp`.
- Lowercase. Letters, digits, and dots; hyphens and underscores cause avoidable friction across the
  two toolchains `[snippet]`.
- No `example`, `test`, `demo`, `tmp`, or a personal domain you might lose.
- Do not encode anything that can change: not the platform (`.ios`, `.android`), not the framework,
  not the year, not the company's current name if a rename is plausible, not "v2".
- Suffix only what is genuinely a different app. `com.tallyhoo.app` and `com.tallyhoo.app.debug` are
  different apps and that is the point — a debug suffix lets both builds sit on one device. It must be
  a **suffix on the debug variant**, never a change to the release id.
- Extensions, widgets, watch apps, and App Clips take **child** identifiers of the app's
  (`com.tallyhoo.app.widget`). Under manual signing each needs its own provisioning profile and the
  same version and build number as the host `[verified]`.

## Wildcard vs explicit, on iOS

Register an **explicit** (non-wildcard) bundle id. A wildcard App ID cannot carry the capabilities most
real apps need — an app with **in-app purchases or push notifications requires an explicit bundle id**
`[verified]`. A wildcard is only ever a shortcut for a throwaway build, and switching from wildcard to
explicit later means new profiles and a re-signed build.

## What is changeable afterwards, and what is not

| Thing | Changeable? |
| :--- | :--- |
| App **name** on either store | Yes, subject to review and metadata rules |
| Display name on device | Yes |
| Marketing version / `versionName` | Yes, every release |
| Icon, screenshots, description | Yes |
| Developer/seller name | Only by transferring the app or changing the account, both processes |
| **iOS bundle id, once an app record exists for it** | No `[snippet]` — the id is bound to the App Store Connect app record |
| **Android `applicationId`, once published** | No `[snippet]` — a different `applicationId` is a different app on Play, with no upgrade path from the old one |

The Android consequence is worth stating bluntly, because it is the one people try to talk their way
out of: changing `applicationId` after publishing does not rename your app. It creates a second app.
Existing users keep the old one, receive no update, and have to find and install the new one
manually. The same is true on iOS with a new bundle id. This is also why a lost Android **app signing**
key on an app not enrolled in Play App Signing is unrecoverable — the only remedy is republishing
under a new package name `[verified]`.

## Creating the app records

Do this in phase 1, immediately after enrollment completes, with the final id. An upload is matched to
an app by **bundle id plus version** `[verified]`, so a missing record produces a late and misleading
error rather than a clear one.

**iOS, in order:**

1. Developer Portal → Certificates, Identifiers & Profiles → **Identifiers** → register the explicit
   App ID, and enable exactly the capabilities the app will need. Adding one later means regenerating
   profiles.
2. App Store Connect → **Apps** → **+** → new app: platform iOS, name, primary language, **bundle id**
   (picked from the registered identifiers), and SKU. The SKU is internal and never shown; use the
   bundle id.
3. Note that the App Store Connect record now owns that bundle id. Set the name deliberately — it is
   changeable, but it is what reviewers and testers see from now on.

**Android, in order:**

1. Play Console → **Create app** → app name, default language, app or game, free or paid.
2. **Free vs paid is one-way for a paid app**: a paid app can become free, but a free app cannot later
   be made paid `[snippet]`. If there is any chance of a paid tier, resolve it before creating the
   record, or plan on in-app purchases instead.
3. The `applicationId` is bound to the app on **first upload**, not at record creation — which is a
   reason to get the shell uploaded in phase 3 rather than leaving the record empty.

## Everything downstream that hardcodes it

Write the id once and reference it. When it appears literally in more than one place, they drift.

- Android `defaultConfig.applicationId`; the debug variant's `applicationIdSuffix`
- iOS `PRODUCT_BUNDLE_IDENTIFIER` per configuration; every extension target's id
- `ExportOptions.plist` `provisioningProfiles` dictionary — keyed by bundle id `[verified]`
- fastlane `Appfile` (`app_identifier`, `package_name`)
- CI workflow inputs and any `--package` / `--app_identifier` flag
- Push certificates and APNs keys; associated-domains / App Links verification files
- IAP product identifiers, which are conventionally prefixed with it
- Deep link schemes, universal links, and the Android App Links `assetlinks.json`
- Analytics and crash-reporting project configuration

## The one-line check

Before phase 2 begins, this should hold:

```bash
# Android
grep -rn "applicationId" app/build.gradle.kts
# iOS
xcodebuild -showBuildSettings -workspace MyApp.xcworkspace -scheme MyApp \
  -configuration Release -destination 'generic/platform=iOS' \
  | grep PRODUCT_BUNDLE_IDENTIFIER
```

Both should print the same string, and that string should match both store records. If it does not,
fix it now — it is a five-minute edit today and a new app record later.
