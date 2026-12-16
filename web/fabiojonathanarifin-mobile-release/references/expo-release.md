# Expo release steps

## Resolve the target

Use the EAS CLI version selected by the repo or CI. Set the app directory as the working directory in a monorepo. Use separate build and submit profile names when the repo does. The examples below assume a build profile named `production`, a TestFlight submit profile named `testflight`, and an Android submit profile named `play-internal`. Substitute actual names and the verified build ID.

For a new Expo project without EAS setup, follow [the first build guide](https://docs.expo.dev/build/setup/) to link the correct Expo project and configure the build profile. Review the generated config before using it.

The validator calls `eas config` for the selected platform and build profile. It checks the resolved identifier and rejects internal, development, and simulator profiles, as well as Android profiles that explicitly request an APK. Check custom workflows, Gradle commands, flavors, and native targets in the repo and confirm the resulting binary.

Check the EAS environment and any platform-specific overrides. For `requiredLocalEnv`, export only the variables your local release command actually needs or run the helper inside the project's existing environment setup. The helper checks the inherited process environment. Confirm cloud-only secrets by name and availability in the relevant EAS environment or through build evidence. Keep raw config output private. [Expo environment variables](https://docs.expo.dev/eas/environment-variables/usage/)

Compare the marketing version and the effective iOS build number or Android version code against the destination's existing builds. If EAS has remote versioning, inspect its current version as an input and record the version of the final artifact after auto-increment. For projects with native directories, verify the selected Xcode target or Gradle variant and its resulting version. [Expo app version management](https://docs.expo.dev/build-reference/app-versions/)

```bash
eas build:version:get --platform ios --profile production
```

## Build and inspect

Run one command for each requested platform.

```bash
eas build --platform ios --profile production
eas build --platform android --profile production
```

Check the resulting EAS build by ID.

```bash
eas build:view "$BUILD_ID"
```

Record the source commit, build ID, identifier, version, build number or version code, and artifact type. For a store build, expect an iOS IPA or Android AAB. Check signing identity and native entitlements when the build changes anything that depends on them.

## Upload a specific build

Before upload, inspect the destination in the effective submit profile, including any inherited settings. Confirm the App Store Connect app record (`ascAppId`) or the Google Play app, Android `track` and `releaseStatus`. Review the selected CLI's help if the repo pins an older version.

```bash
eas submit --platform ios --profile testflight --id "$IOS_BUILD_ID"
eas submit --platform android --profile play-internal --id "$ANDROID_BUILD_ID"
```

- **iOS.** After processing, verify the exact build in App Store Connect and check the intended TestFlight group. App Store review and public release are separate steps.
- **Android.** Verify the build is on the intended track with the expected status. For a first upload with current EAS Submit, complete the Play app and Google service account setup and target internal testing. A production track can affect users directly.
- If a build or submission command times out, check Expo and the destination for an existing job or upload before retrying.
- For a public release, record the intended review, release timing, and rollout settings. Confirm them in the store console before the final action.

[Expo CLI reference](https://docs.expo.dev/eas/cli/) · [iOS submission](https://docs.expo.dev/submit/ios/) · [Android submission](https://docs.expo.dev/submit/android/) · [Submit profiles](https://docs.expo.dev/submit/eas-json/)
