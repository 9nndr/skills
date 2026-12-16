# Store evidence

Check the requirements that apply to the release candidate and its actual device families and locales. The project may already have store assets, native validation, and device tests to reuse.

## Native privacy

- **iOS usage descriptions.** Check the final app's `Info.plist` for each protected capability the app uses, such as `NSCameraUsageDescription` or `NSMicrophoneUsageDescription`. Review localized purpose strings where present. For Expo managed projects, values can come from `ios.infoPlist` or config plugins. Inspect the built plist because plugins and checked-in native files can change what ships.
- **iOS privacy manifests.** Inspect `PrivacyInfo.xcprivacy` in the archive and the applicable manifests in bundled SDKs. Review the actual required-reason API declarations, collected data, and tracking fields. In Expo projects, inspect `ios.privacyManifests` and native config as applicable. Use the archive privacy report where available and reconcile it with the App Store Connect disclosures.
- **Android.** Inspect the merged release manifest for permissions introduced by dependencies. Check that the Google Play Data safety answers match the app and SDKs, and that current Play policy and target API requirements are satisfied.

On macOS, inspect the actual app bundle from the Xcode archive or unpacked IPA. For example, run `plutil -p /path/to/App.app/Info.plist` and `find /path/to/App.app -name PrivacyInfo.xcprivacy`. Inspect each relevant manifest with `plutil -p`. Keep private paths and identifiers out of shared logs.

[Apple privacy manifests](https://developer.apple.com/documentation/bundleresources/privacy-manifest-files) · [Expo Apple privacy guidance](https://docs.expo.dev/guides/apple-privacy/) · [Google Play Data safety](https://support.google.com/googleplay/android-developer/answer/10787469)

## Listing assets

Read the current store requirements for the target device families and locales. Measure the exported files and check accepted dimensions, orientation, format, alpha, and count. ImageMagick users can run this for each screenshot. On macOS, `sips -g pixelWidth -g pixelHeight -g hasAlpha file.png` is another option.

```bash
magick identify -format '%f %wx%h %[channels]\n' path/to/screenshot.png
```

Use the store listing to verify reviewer access, support and privacy links, release notes, and any locale-specific assets. Confirm that the screenshots match the candidate app and its features.

[Apple screenshot specifications](https://developer.apple.com/help/app-store-connect/reference/app-information/screenshot-specifications) · [Play preview assets](https://support.google.com/googleplay/android-developer/answer/9866151)

## RevenueCat

1. Match the installed candidate's store app and RevenueCat project to the intended environment. Check the live offering, package-to-product mapping, and the exact entitlement identifier the app reads in `customerInfo.entitlements.active`. Product IDs and entitlement IDs occupy different fields.
2. Use a sandbox tester and the applicable TestFlight or Play testing setup. Purchase an applicable package on the installed candidate. Confirm active access in the app and RevenueCat. Restore with a fresh install or a supported test scenario. Test downgrade or expiry when the change touches that behavior.
3. If a backend consumes webhooks, verify that the intended test endpoint accepts the authenticated sandbox event. Confirm delivery, the expected user and entitlement mapping, and the resulting backend state. With a sandbox test target, verify that duplicate delivery of the same event ID leaves one correct result. A dashboard test event can check delivery, while a sandbox purchase gives evidence of the real entitlement and sync path.

[RevenueCat entitlements](https://www.revenuecat.com/docs/getting-started/entitlements) · [RevenueCat webhooks](https://www.revenuecat.com/docs/integrations/webhooks)
