# Platform specifics

Read the section for every platform the app ships on. Apple's own reference for asset sizes is [Screenshot specifications](https://developer.apple.com/help/app-store-connect/reference/screenshot-specifications). The sizes below are common accepted ones: if ASC rejects a size, trust ASC.

## Shared by all platforms

- **One app record, many platforms.**
  - In ASC an app can have iOS, macOS, tvOS and visionOS versions under one record. Use the "Add Platform" button on the app page.
  - Sharing the **same bundle ID** gives **Universal Purchase**: one purchase or subscription works on every platform.
  - Each platform version is filled in, reviewed and released separately.
- **Archive destinations:**
  - `generic/platform=iOS`;
  - `generic/platform=macOS`;
  - `generic/platform=tvOS`;
  - `generic/platform=visionOS`;
  - watchOS is embedded in the iOS archive, or archived alone for watch-only apps.
- **App icon.** 1024×1024 master in the asset catalog: no transparency on iOS/iPadOS/watchOS, no rounded corners baked in. Platforms with layered icons (visionOS, tvOS) need layers, see below.
- **Privacy manifest** (`PrivacyInfo.xcprivacy`) is required if the app or its SDKs use "required-reason" APIs. Common reasons:
  - `UserDefaults`: CA92.1;
  - file timestamps: C617.1;
  - system boot time: 35F9.1;
  - disk space: E174.1.

  Third-party SDKs must ship their own manifest and signature. An upload warning email (ITMS-91053) lists anything missing.
- **Build number** must increase for every upload of the same version on that platform.

## iOS (iPhone)

- **Info.plist must-haves:**
  - launch screen (`UILaunchScreen`): ITMS-90870 without it on the iOS 27 SDK;
  - **all four orientations** for resizable scenes (iOS 27 multitasking, foldable iPhone);
  - permission usage strings;
  - `ITSAppUsesNonExemptEncryption`.
- **Layout:** use size classes and geometry, not device checks. For foldables, check the folded and open sizes. Apple's resizability guidance applies.
- **Screenshots:**
  - Ship the largest class: 6.9" at **1320×2868** (or 1290×2796 / 1260×2736). Smaller iPhones scale from it.
  - The 6.3" class (1206×2622 / 1179×2556) is accepted too.
  - Landscape is the same numbers swapped.
  - A foldable iPhone (iPhone Duo) takes its own set: outer 1398×2034, inner 2007×2853. Required for every submission from April 2027.
  - Full table: `store-assets.md`.
- **Product page art** (iOS 27+ viewers):
  - header 21:9 at 3840×1646;
  - search results 3:2, from 1920×1280 to 3840×2560;
  - or one universal 16:9 asset at **5244×2950 PNG** for both.
- **App preview videos** (optional): 15–30 s, iPhone resolution 886×1920 (landscape 1920×886), ≤ 30 fps, no device frames. Details in `store-assets.md`.

## iPadOS

- **Opting in or out:**
  - An iPhone app becomes an iPad app when `TARGETED_DEVICE_FAMILY` contains `2`.
  - XcodeGen's application preset sets `"1,2"` at target level, so set it explicitly per target if iPhone-only.
  - Verify with `PlistBuddy -c "Print :UIDeviceFamily"` on the archived app.
  - iPad support can't be removed after the first public release.
- **Required screenshots:** 13" iPad at 2064×2752 or 2048×2732 (portrait or landscape). The 11" class scales from it.
- **iPadOS 26+ windowing:** the app must resize freely (all orientations, no `UIRequiresFullScreen`). Test small windows, Stage Manager and split view. Keyboard shortcuts and pointer support are reviewed favourably.
- An iPhone-only app still runs on iPad in compatibility mode. That's fine and needs no iPad screenshots.

## macOS

Two distribution routes. Pick per app, or do both.

### Mac App Store
- **Sandbox is mandatory:** `com.apple.security.app-sandbox = YES`. Add only the entitlements you need:
  - network client;
  - user-selected files (read-only or read-write);
  - camera/microphone;
  - Bluetooth;
  - …
- **Info.plist:**
  - `LSApplicationCategoryType`, e.g. `public.app-category.lifestyle`;
  - `LSMinimumSystemVersion`;
  - icon with all mac sizes from the 1024 master.
- **Archive:** `-destination 'generic/platform=macOS'`, then export with the same `app-store-connect` ExportOptions. It produces a `.pkg` for upload.
- **Screenshots:** 16:10 at 1280×800, 1440×900, 2560×1600 or 2880×1800; 1–10 of them.
- **Mac Catalyst** (an iPad app built for Mac): enable "Mac" in the iOS target. It ships as a macOS platform version with its own screenshots.
- **"Designed for iPad" on Apple-silicon Macs:** iPhone/iPad apps appear on the Mac App Store automatically. You can opt out in Pricing and Availability if the app makes no sense on Mac (e.g. needs Bluetooth accessories or a camera).

### Outside the App Store (Developer ID + notarization)
1. Sign with a **Developer ID Application** certificate and the **hardened runtime** on (`ENABLE_HARDENED_RUNTIME = YES`).
2. Export with `method` `developer-id` (template `ExportOptions-DeveloperID.plist`).
3. Package: a `.dmg` (`hdiutil create -volname App -srcfolder App.app -ov -format UDZO App.dmg`), a `.zip`, or a signed `.pkg` (Developer ID Installer certificate).
4. Notarize and staple:
   ```bash
   xcrun notarytool store-credentials notary --apple-id <id> --team-id <TEAM> --password <app-specific-password>   # once
   xcrun notarytool submit App.dmg --keychain-profile notary --wait
   xcrun stapler staple App.dmg
   spctl -a -vvv -t install App.dmg     # should say: accepted, source=Notarized Developer ID
   ```
   The app-specific password is the user's to create at appleid.apple.com. Never ask them to paste it in chat: let them run `store-credentials` themselves.
5. **Updates:** Sparkle (`SUFeedURL` + EdDSA-signed appcast) or your own mechanism. Host the DMG on GitHub Releases, your site or a CDN.

## watchOS

- **Two shapes:**
  - a **companion** watch app, embedded in the iOS app (single "Watch App" target since Xcode 14);
  - an **independent** app (`WKRunsIndependentlyOfCompanionApp = YES`), installable from the watch's App Store without the iPhone app.

  A watch-only app is still uploaded under an iOS app record; its archive just contains no iPhone app.
- **Upload:** it ships inside the iOS archive. Screenshots go in the iOS version page, "Apple Watch" section.
- **Screenshots** (one size set is enough; ASC scales the rest):
  - Ultra 3: 422×514;
  - Ultra / Ultra 2: 410×502;
  - Series 10–11 (46 mm): 416×496;
  - Series 7–9 (45 mm): 396×484;
  - Series 4–6 / SE (44 mm): 368×448;
  - Series 3: 312×390.
- **Icon:** 1024×1024, no transparency. The system masks it to a circle, so keep important content central.
- **Review:** complications and widgets (WidgetKit) and Smart Stack relevance get looked at. Background refresh must be justified. HealthKit needs a privacy policy that covers health data.

## visionOS

- **Native visionOS app:** add the visionOS destination, archive `generic/platform=visionOS`, then upload as the visionOS platform version.
- **Compatible iPad/iPhone apps** appear on Apple Vision Pro automatically. You can opt out in Pricing and Availability if the app relies on unavailable hardware (e.g. GPS, Bluetooth accessories, rear camera).
- **Screenshots:** 3840×2160 (16:9), up to 10. Show the app in a real environment: windows, volumes and immersive space.
- **Icon:** a **layered** "Solid Image Stack" with 1–3 layers of 1024×1024. The back layer is opaque; front layers are transparent for parallax.
- **Review notes:** say which spaces and immersion levels to try, and any required gestures or hand-tracking or world-sensing permissions (with usage strings). Enterprise-only APIs (e.g. main camera access) aren't allowed on the public App Store.

## tvOS

- **Archive:** `generic/platform=tvOS`, uploaded as the tvOS platform version.
- **Screenshots:** 1920×1080 or 3840×2160.
- **Icons:**
  - layered app icon (2–5 layers), 400×240 at @1x/@2x on the Home screen;
  - App Store icon 1280×768;
  - **Top Shelf** image, 1920×720 or 2320×720 wide at @1x/@2x.
- **Focus engine:** everything must be reachable with the Siri Remote. Review rejects touch-only UI.

## Cross-platform stacks (React Native, Expo, Flutter, Capacitor)

The Store rules are the same; only the build and upload steps differ. Native settings still live in the generated iOS project or its config, so the Info.plist, entitlements and device-family checks above apply.

- **Expo (EAS):**
  - Set `ios.bundleIdentifier`, `ios.buildNumber`, `ios.infoPlist`, `ios.supportsTablet` and `ios.privacyManifests` in `app.json` / `app.config.*`.
  - Build with `eas build -p ios --profile production`, then upload with `eas submit -p ios` (it uses an ASC API key).
  - `supportsTablet: false` keeps the app iPhone-only.
  - `expo-updates` (OTA) may ship bug fixes, never new features or a changed purpose.
- **React Native (bare):**
  - Run `cd ios && pod install`, then archive the `.xcworkspace` (not the `.xcodeproj`) with the same `xcodebuild` commands.
  - Make sure the Release scheme bundles the JS (no Metro dependency) and has dev menus off.
- **Flutter:**
  - Set the version and build in `pubspec.yaml` (`version: 1.2.0+7`).
  - `flutter build ipa --release --export-options-plist=ExportOptions.plist` produces the `.ipa`. Upload it with Transporter or `xcrun altool`.
  - Native settings are in `ios/Runner/Info.plist` and `Runner.xcodeproj`.
- **Capacitor / Ionic / Cordova:** run `npx cap sync ios`, then archive the iOS project. The app must do more than show a website (guideline 4.2): use native features, offline states and real navigation.
- **Game engines (Unity, Godot, Unreal):** export the Xcode project, then archive it like a native app. Check that the engine's privacy manifest and SDKs are included.

## TestFlight (all platforms)

- **Internal testing:** up to 100 team members, no review, available right after processing.
- **External testing:** up to 10,000 testers via email or a **public link**.
  - The first build of each version needs **Beta App Review** (usually < 1 day).
  - Fill in "What to Test", a beta description, a feedback email and a privacy URL.
- Builds expire after 90 days.
- Export compliance must be answered, or set via `ITSAppUsesNonExemptEncryption`.

## Other distribution routes (only if asked)

- **Ad Hoc:** registered device UDIDs, up to 100 per device type per year.
- **Custom apps / Apple Business Manager:** private B2B distribution through ASC.
- **Enterprise program:** in-house only, never for the public.
- **EU (DMA):** alternative app marketplaces and web distribution need notarization for iOS and specific entitlements and terms. Check the current Apple terms before suggesting them.
