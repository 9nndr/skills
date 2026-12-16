---
name: mobile-release
description: Prepare an Expo app for its first App Store or Google Play submission. Use to check developer account and store setup, resolve an EAS release profile, verify a store build, or find blockers before review. Also supports routine Expo release preflight.
license: MIT
---

# Mobile release

For a first submission, start with [the first release checklist](references/first-release.md). For an update, use the app's existing release instructions and recheck the parts affected by the change. Use [Expo release steps](references/expo-release.md) for commands and [store evidence](references/store-evidence.md) for native privacy, listing assets, and RevenueCat. Use [review readiness](references/review-readiness.md) for live website and legal links, reviewer access, paywalls, rating prompts, and candidate checks before review. Use [platform gates](references/platform-gates.md) for app-specific declarations, regional eligibility, and binary requirements.

## Check the target

1. Identify the app directory, platform, version, and destination. Read the repo's release instructions, EAS profiles, CI workflow, and Expo app config. Get the expected app identifier from the intended store record or an independently recorded decision. For updates, the last verified release can also establish the intended identifier.
2. Decide which stage the user wants. Check prerequisites for that stage. Treat build, beta upload, review submission, and public release as distinct actions. Run a command that changes external state only within the user's authorization for the app, action, and destination.
3. Run the validator from the Expo app directory. Use the app's release target file or create one with [the template](examples/mobile-release.json) using the confirmed values.

```bash
bash /path/to/mobile-release/scripts/check_env.sh ios production mobile-release.json
```

Treat a pass as evidence about the resolved config. Check the actual native target in apps with checked-in iOS or Android projects. Check the signed artifact and the store's existing build numbers before upload.

## Report readiness

For a beta upload, confirm the exact candidate and TestFlight group or Play track. Smoke-test the build installed from the testing destination. Check one core flow plus applicable sign-in, purchases, notifications, and other changes that affect the candidate.

Before review, use a row for each applicable gate and record **verified**, **blocked**, or **pending** with the evidence or next action. Omit inapplicable checks or mark the reason. Use **ready to submit** when the applicable gates have been verified. Store approval comes from the store console. After an authorized submission or release, verify processing, review or rollout status, and the version shown at the destination.

Report the build profile, version, exact build ID when available, destination, and results. Keep credentials, raw app config, reviewer passwords, and webhook bodies out of reports.

For an existing Fastlane setup, use the repo's verified lanes for its build and upload steps. The bundled validator expects EAS config. For an OTA request, check the installed binary's Expo Updates setup, channel, and runtime compatibility. A native change needs a binary. [Expo Updates runtime versions](https://docs.expo.dev/eas-update/runtime-versions/)
