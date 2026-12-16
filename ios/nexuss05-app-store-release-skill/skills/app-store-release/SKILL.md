---
name: app-store-release
description: "Use when an Apple-platform app must be prepared, uploaded, tested or submitted: iOS, iPadOS, macOS (Mac App Store or Developer ID + notarization), watchOS, visionOS, tvOS, TestFlight. Covers project and Info.plist requirements, archive/upload, App Store Connect records and multi-platform versions, metadata in many languages, screenshots and product-page art, support/privacy/marketing pages and their hosting (GitHub Pages, Vercel, own site), App Privacy, age rating, pricing, in-app purchases, review notes and demo accounts, getting a backend production-ready (CloudKit, Firebase, Supabase, own server, push notifications), auditing code and metadata against the App Store Review Guidelines before submission (Swift, React Native, Expo, Flutter), and fixing 'Unable to Add for Review' or rejection issues."
---

# Apple app release playbook

This is a step-by-step path from source code to **"Add for Review"**, for any Apple platform and any backend. Answer in the user's language.

**Routing.** Read only the references you need:

| If the app… | Read |
|---|---|
| ships on iPhone, iPad, Mac, Apple Watch, Vision Pro or Apple TV | `references/platforms.md`, the matching sections |
| uses CloudKit, Firebase, Supabase, its own server, push, in-app purchases, accounts | `references/backends.md`, the matching sections |
| needs App Store Connect filled in quickly or verified | `references/asc-api.md` |
| needs support/privacy/marketing pages and hosting | `references/web-pages.md` |
| must be checked for App Review rejection risks (code, settings, metadata) | `references/review-audit.md` |
| needs screenshots, app previews, icon, header/search art or In-App Event images | `references/store-assets.md` |

Templates are in `templates/`: ExportOptions for App Store and Developer ID, and `check_assets.py`, which validates image sizes, alpha and format before upload.

## Your defaults (fill in once)

Before the first use, ask the user for these and remember them (agent memory, `CLAUDE.md`, `AGENTS.md` or your agent's rules file). Never guess them, and never invent personal data.

| Key | Example |
|---|---|
| Apple Developer Team ID | `ABCDE12345` |
| Bundle ID pattern | `com.yourname.<appname>` |
| Copyright line | `© 2026 Your Name` |
| Primary language / Store languages | `en-US` / en-US, it, fr-FR, de-DE, es-ES, pt-BR, … |
| Support / contact email | `support@example.com` |
| Where the web pages live | GitHub Pages, Vercel or own domain |
| GitHub account for repos | `your-username` |
| Default price | Free |
| Default availability | All countries/regions, new ones added automatically |

## Ground rules

- **One simulator at a time.** Check `xcrun simctl list devices | grep Booted` and shut down anything running before booting another.
- **Never install on the user's physical devices** unless asked in the conversation.
- **Never click "Add for Review" or "Submit"**, or release a version, unless the user explicitly asks. Stop at "ready" and say so.
- **Irreversible or production actions are the user's click:**
  - deploying a CloudKit schema to Production;
  - production database migrations;
  - deleting builds, records or keys.

  Prepare everything, let them confirm, then verify the result.
- **Personal data and secrets are the user's to enter:**
  - phone, address, EU trader (DSA) details, banking and tax forms;
  - passwords, `.p8` keys, app-specific passwords.

  Never ask them to paste secrets into chat. Let them run the command that stores them, e.g. `notarytool store-credentials`.
- **Change only what was asked.** If you notice something else, report it and ask.
- **Verify every write** by reading it back after a reload. App Store Connect can report success while a field silently failed.

## 0. Gather once, up front

Ask only what's missing, in one question round:
- **Stack:** Swift/SwiftUI, Objective-C, React Native, Expo, Flutter, Capacitor or a game engine. Cross-platform build notes are in `platforms.md`.
- **Platforms:** iPhone, iPad, Mac (App Store / direct download / both), Apple Watch (companion or independent), Vision Pro (native or iPad-compatible), Apple TV.
- **Name.** Max 30 characters, unique store-wide. Default to the bare brand; add a tagline only if the user wants one.
- **Bundle ID**, primary category and secondary category.
- **Business model:** free, paid, in-app purchases, subscriptions, ads.
- **Price and availability:** the app's price (Free or an amount, in which base country/region), the countries/regions where it's sold (all, or which to include/exclude), whether new countries are added automatically, and, for iPhone/iPad apps, whether it should also appear on Apple-silicon Macs and Vision Pro. Use the defaults if the user has them, but say which ones you're applying.
- **Accounts:** none, Sign in with Apple, email, social. If there's a login, a reviewer demo account is needed.
- **Backend:** none, CloudKit, Firebase, Supabase, own server or serverless. Also: push notifications?
- **Languages**, pages hosting, contact email, release mode (automatic or manual, phased release).

## 1. Project hygiene

1. **Consistent naming.** Covers:
   - target/product name and display name;
   - bundle IDs (extensions are `<app>.<Extension>`);
   - entitlements, iCloud containers, app groups;
   - URL schemes, Keychain services;
   - every user-facing string.

   Build and run the tests after any rename.
2. **Info.plist and entitlements per platform.** See `platforms.md`. Common must-haves:
   - launch screen (iOS);
   - all orientations / resizable scenes (iOS 27, iPadOS);
   - sandbox (Mac App Store);
   - hardened runtime (Developer ID);
   - usage strings for every permission (localized in `InfoPlist.xcstrings`);
   - `ITSAppUsesNonExemptEncryption`;
   - `CFBundleLocalizations`.
3. **Device family.** Decide iPhone-only vs universal before the first public release, and verify `UIDeviceFamily` in the archive. XcodeGen's preset silently adds iPad.
4. **Privacy manifest** (`PrivacyInfo.xcprivacy`) for required-reason APIs and tracking domains. Third-party SDKs must bring theirs.
5. **Screenshot hooks (DEBUG only).** An environment switch (e.g. `APP_DEMO=<scene>`) that opens each Store screen with realistic fake data, plus optional live language switching. Keep it in `#if DEBUG`.
6. **Build configuration per environment.** Debug talks to dev or sandbox, Release to production (`.xcconfig` values, CloudKit environment, APNs environment). See `backends.md`.
7. **Bump the build number** for every upload of the same version.

## 2. Archive and upload

```bash
xcodegen generate   # if using XcodeGen
xcodebuild -scheme <App> -configuration Release -destination 'generic/platform=<iOS|macOS|tvOS|visionOS>' \
  -archivePath build/release/<App>.xcarchive -allowProvisioningUpdates archive -quiet
xcodebuild -exportArchive -archivePath build/release/<App>.xcarchive \
  -exportOptionsPlist templates/ExportOptions.plist -exportPath build/release/export \
  -allowProvisioningUpdates 2>&1 | grep -vE "Progress [0-9]+%: (Checking|“DTApp)" | tail -8
```
- With `destination = upload` the export uploads directly. Success prints `Upload succeeded`.
- Alternatives: Xcode Organizer, Transporter, `xcrun altool --upload-package` with an API key.
- **Processing** takes about 5–15 minutes, and you get an email if it fails (missing icons, privacy manifest, entitlements).
- **watchOS** rides inside the iOS upload. **Mac Developer ID** builds don't go to ASC: they get notarized instead (`platforms.md`).
- Keep `build/` in `.gitignore`.

## 3. App Store Connect record

- Create the app: Apps → "+" → New App. Set platform(s), name, primary language, bundle ID and SKU.
- More platforms on the same record: use "Add Platform". Sharing a bundle ID gives Universal Purchase.
- Fill in, once per app:
  - categories;
  - **age rating** questionnaire (tiers 4+, 9+, 13+, 16+, 18+);
  - **content rights**;
  - **App Privacy** (data types, linked or not, tracking), and publish it;
  - **Pricing and Availability**: both parts, see below;
  - EU **trader status** (DSA) if distributing in the EU.
- Speed and verification: `references/asc-api.md`.

### Pricing and Availability (never skip)

This is an app-level page in the sidebar, not on the version page, so it's easy to miss. **A new app has no price and no availability until someone sets them. "Free" is not applied by default**, and without both the app can't be added for review or appear in any store. Do both parts, with the values gathered in §0:

1. **App price → current price.** Use "Add Pricing" (or edit the price schedule):
   - base country/region (usually the user's own; other storefronts are equalized from it);
   - price: Free (0) or the chosen amount;
   - start date: today, unless the user wants a scheduled change.

   Confirm and save. The page must then show a **current price** for the base country.
2. **App availability.** Use "Set Up Availability" (or "Edit"):
   - select all countries/regions, or only the ones the user chose;
   - set "make available in new countries/regions automatically" as the user wants;
   - regions that need extra documents (e.g. China mainland needs an ICP filing number) must be completed or excluded.

   Confirm and save. The page must then show the **number of countries/regions** the app is available in.
3. **Other platforms (iPhone/iPad apps only):** availability on Apple-silicon Macs and on Apple Vision Pro, opt in or out as agreed (`platforms.md`).
4. **Pre-orders** only if the user asked for them.
5. **Verify after a reload** (or with the API reads in `asc-api.md`): current price and the availability count are both shown. If either is still empty, it isn't done.

Price changes and availability are business decisions: if the user hasn't stated them and has no default, ask, don't assume.

## 4. Metadata per language

Limits:
- name 30;
- subtitle 30;
- promotional text 170;
- description 4000;
- keywords 100 bytes, comma-separated, no spaces, don't repeat words already in the name/subtitle;
- "What's New" 4000 (from version 2 on).

Keep a source of truth in the repo, e.g. `AppStore/metadata.json` (locale → name, subtitle, promotionalText, description, keywords, screenshotCaptions, whatsNew), and keep it in sync with ASC.

Description template (plain text, UPPERCASE section titles, "•" bullets):
1. A hook line.
2. A short paragraph.
3. HOW IT WORKS.
4. WHAT YOU CAN DO.
5. PRIVACY.
6. MADE WITH CARE.
7. WHAT YOU NEED: only the essentials, e.g. a required accessory.
8. A sign-off.

Don't list obvious requirements, internal model numbers or other companies' app names. Translate natively (typography, Simplified vs Traditional Chinese).

## 5. Graphics

Follow `references/store-assets.md`.
- **Specs:** exact sizes per device and placement; previews (886×1920, 15–30 s); header 3840×1646 or universal 5244×2950 PNG; search results 3:2.
- **The "never" list:** no prices, awards, ratings, other platforms, fake data, or anything that isn't 4+.
- **Pipeline:** capture real screens on **one** simulator with the DEBUG demo hooks and a clean status bar, then compose with a script.
- **Validate:** run `python3 templates/check_assets.py <folders>` before uploading, and check every locale for untranslated UI.

## 6. Support, privacy and marketing pages

- ASC needs a Support URL (version, every locale) and a Privacy Policy URL (app info, every locale). A Marketing URL is optional.
- Generate the pages, host them on GitHub Pages, Vercel or your own site, and verify they're live: `references/web-pages.md`.
- The privacy policy must match the App Privacy answers and the backend's real behaviour.

## 7. Backend production readiness

- Do the matching sections of `references/backends.md`:
  - CloudKit production schema;
  - Firebase rules and keys;
  - Supabase RLS and migrations;
  - server env and secrets;
  - APNs environment;
  - IAP agreements and products;
  - Sign in with Apple and account deletion.
- Then do a clean-install test of the **release** build on a TestFlight device.

## 8. TestFlight (recommended before the first review)

- Internal testers get builds right away.
- External testers and a public link need Beta App Review for the first build of a version.
- Fill in "What to Test", a feedback email and the beta app description.
- Fix anything that only breaks in release or production here, not in App Review.

## 9. "Add for Review" checklist

Run the **review audit** first (`references/review-audit.md`): it scans the code, settings and metadata for rejection risks and returns findings with `file:line` evidence and fixes. Then confirm the items below.

- [ ] Newest build attached for each platform version (`VALID`), with the expected device family.
- [ ] Name, subtitle, description, keywords, promotional text (and What's New for updates) in every locale.
- [ ] Support URL in every version locale; Privacy Policy URL in every app-info locale.
- [ ] Every required screenshot class for every platform. iPad 13" is required if the build supports iPad.
- [ ] App Privacy published. Age rating (including the social media questions), content rights, copyright. Regulated medical device status answered if distributing in the EEA, UK or US (`review-audit.md`).
- [ ] Pricing and Availability → **current price** set (Free counts, but must be saved explicitly).
- [ ] Pricing and Availability → **app availability** set: available in at least one country/region, matching what the user chose. Region-specific documents done, or those regions excluded (e.g. China mainland).
- [ ] In-app purchases (if any): products "Ready to Submit" and selected on the version; Paid Apps agreement active.
- [ ] App Review information:
  - contact;
  - demo account valid for at least two weeks, **or** "Sign-in required" unchecked;
  - review notes in English;
  - demo video when hardware, two devices or a hard-to-reach state is involved.
- [ ] Export compliance answered (or `ITSAppUsesNonExemptEncryption`).
- [ ] Backend in production and verified (§7).
- [ ] Release option chosen (automatic, manual, scheduled; phased release for updates).

Review notes (English, ≤4000 chars). For a new app or a major version, fill in the template in `references/review-audit.md` ("Review notes for a new app or a major version"). It has six parts:
1. device screen recording;
2. purpose;
3. access and demo credentials, feature flags, new features described specifically;
4. external services, including AI providers;
5. regional differences;
6. regulated-industry documents.

For a small update, specific What's New-style notes on what changed and how to reach it are enough.

## 10. After submission

- **"Unable to Add for Review".** ASC lists what's missing. Match each item to the §9 checklist and fix it there. A price or availability that was never set (§3) is one of the most common causes.
- **Rejection.** Read the guideline cited, and re-run the matching section of `references/review-audit.md`. Reply in Resolution Center with specifics, or fix and resubmit. A metadata-only fix doesn't need a new build.
- **Updates.**
  - New version in ASC, bump the version and build, write What's New.
  - Keep backends backward compatible with older app versions.
  - Use phased release for risky changes.
- **Mac Developer ID updates.** Publish a new notarized build and an appcast entry (Sparkle).
- **Code backup** (if asked):
  - add a `.gitignore` covering `build/`, `.build/`, `DerivedData/`, `xcuserdata/`, `.DS_Store`, `*.xcarchive`, `*.ipa`, `*.pkg`, `*.dmg`;
  - scan for secrets (`*.p8`, `*.p12`, `*.mobileprovision`, service keys);
  - run `gh repo create <user>/<app> --private --source=. --push`.
