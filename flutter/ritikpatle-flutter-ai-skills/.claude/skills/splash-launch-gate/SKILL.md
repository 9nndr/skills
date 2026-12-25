---
name: splash-launch-gate
description: App start-up — a single native launch screen that matches the theme, a short Flutter splash page (e.g. a lottie animation) with a minimum duration, a launch gate that checks remote config for maintenance mode and required/optional updates before showing the app, and routing new vs returning users. Use when changing anything between tapping the app icon and the first real screen.
---

# Splash and launch gate

## Look first

Find the splash page and its ViewModel, the launch-gate ViewModel and its states, and the
native launch resources (`android/app/src/main/res/values*/`, iOS `LaunchScreen.storyboard`).

## One splash, not two

- Native launch screen: a plain background in the light/dark colour, **no logo**, so the user
  sees only the Flutter splash.
- Android 12+ always shows a system splash: set `windowSplashScreenAnimatedIcon` to a transparent
  drawable and the background to the launch colour. To follow the in-app theme (not just the
  system), read the saved theme natively and call `setSplashScreenTheme` (Android 13+, applies to
  the next launch). Older Android and iOS follow the system appearance.

## Flutter splash

- Plays a short animation for a **minimum** time (about 1 s) while the launch gate checks.
- Leaves only when both the minimum time passed **and** the gate says "ready", using
  `pushReplacementNamed`:
  - first launch (no language/onboarding saved) → onboarding;
  - otherwise → the main shell.

## Launch gate

| State | Shown |
|---|---|
| checking | the splash (only for the first check) |
| maintenance | a maintenance page with the server's message |
| force update | an update page with only "Update now" (opens the store) |
| ready | the app; an optional update shows a dismissible dialog once |

- One shared gate instance for splash and shell, so the shell doesn't re-check and flash.
- Later re-checks (language change, realtime config update) are **silent** and only interrupt
  for maintenance or a forced update.
- Compare the installed version (`package_info_plus`) with the remote minimum/latest versions.
- Keep one update mechanism only — never two competing "update available" prompts.

---

Author: Ritik Patle · Copyright © 2026 Ritik Patle · Free to use under the [MIT License](../../../LICENSE).
