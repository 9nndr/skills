# iOS release pipeline

## Accounts and identifiers

- **Apple Developer Program**, $99/year. An **Organization** account needs a D-U-N-S number and
  takes weeks — start it before you need it. Individual accounts publish under your personal name,
  which is visible on the store page.
- **Bundle ID** is permanent. Register it in Certificates, Identifiers & Profiles with exactly the
  capabilities the app uses (In-App Purchase, Sign in with Apple, Game Center, Push).
  Capabilities added later require regenerating provisioning profiles.

## Signing

Two workable approaches:

| Approach | Use when |
|---|---|
| **Xcode automatic signing** | one developer, one machine |
| **fastlane `match`** | more than one machine or any CI; keeps certificates and profiles in an encrypted git repo so everyone shares one identity |

Do not let several people each create their own distribution certificate — the limit is small and
revoking one breaks everyone else's builds.

You need: a **Distribution certificate**, an **App Store provisioning profile**, and for CI an
**App Store Connect API key** (`.p8`) rather than an Apple ID password.

## Versions

```
CFBundleShortVersionString  — marketing version, what users see ("1.2.0")
CFBundleVersion             — build number, must increase for every upload to App Store Connect
```

A build number may repeat across different marketing versions on some paths, but the simplest
reliable rule is: one monotonic counter, incremented by CI, never edited by hand.

## Build and upload

```bash
xcodebuild -workspace App.xcworkspace -scheme App \
           -configuration Release -archivePath build/App.xcarchive archive

xcodebuild -exportArchive -archivePath build/App.xcarchive \
           -exportOptionsPlist ExportOptions.plist -exportPath build/

xcrun altool --upload-app -f build/App.ipa -t ios \
             --apiKey "$ASC_KEY_ID" --apiIssuer "$ASC_ISSUER_ID"
# or: fastlane pilot upload
```

Validate before uploading (`xcodebuild -exportArchive` then Organizer ▸ Validate, or
`altool --validate-app`). Validation catches missing icons, bad entitlements and unsupported
architectures in seconds, versus an hour of processing followed by an email.

## Info.plist entries that block or delay review

| Key | Why |
|---|---|
| `ITSAppUsesNonExemptEncryption` | set `false` if you only use standard HTTPS — otherwise you answer the export-compliance question at every single upload |
| `NSUserTrackingUsageDescription` | required if you call ATT; must be specific |
| Every `NS*UsageDescription` you touch | a permission prompt with a vague reason is a guideline 5.1.1 rejection |
| `UIRequiredDeviceCapabilities` | wrong values here make the app invisible on devices you support |

## TestFlight

- **Internal testers** (up to 100 App Store Connect users): no review, available in minutes.
- **External testers** (up to 10,000): the first build of a version needs a Beta App Review,
  usually a day. Later builds of the same version generally go straight through.
- Builds expire after 90 days.
- TestFlight uses **sandbox** billing, so IAP behaves like sandbox, not production.

Use internal TestFlight as the daily channel and external for the real pre-launch cohort.

## Submission

1. App Store Connect ▸ your app ▸ a new version
2. Attach the build (after processing, which takes minutes to an hour)
3. Complete: listing (see `store-listing`), age rating questions, privacy labels, export
   compliance, content rights, advertising identifier declaration
4. **Review Information**: a working demo account, and instructions for anything gated. For a
   game with a parent gate, give them the answer. A reviewer who cannot get in rejects.
5. Choose manual or automatic release, and whether to use phased release

## Phased release

7 days by default, over which the update reaches an increasing share of existing users. You can
pause it. New installs always get the latest version regardless. Use it for anything touching
purchases, save data or startup.

## App Review realities

- Typical turnaround is under a day, but plan for several. Do not schedule a launch event against
  a review queue.
- **Expedited review** exists for genuine emergencies and is granted sparingly. Using it for a
  normal launch spends credibility you may want later.
- Rejections arrive with a guideline number and usually a screenshot. Read the number and fix the
  cause; see `review-rejection-playbook.md`.
- A rejection is not a strike. Repeatedly resubmitting an unchanged binary with an argument is.
