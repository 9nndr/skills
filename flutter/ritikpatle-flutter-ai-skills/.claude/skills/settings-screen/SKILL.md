---
name: settings-screen
description: A settings screen and the small pages it leads to — theme (light/dark/system) and language toggles, links to other sections, static content pages (about, privacy) loaded from the API, a change-app-icon picker over a platform channel, and the app version. Use when changing settings, static pages, or the app-icon picker.
---

# Settings and related pages

## Look first

Find the settings page and ViewModel, the theme and locale Cubits, the static-page feature, and
the app-icon service.

## Settings page

- **Theme:** segmented toggle light / dark / system (app-wide theme Cubit, saved).
- **Language:** toggle between supported languages (app-wide locale Cubit, saved).
- **Links:** rows to the app's other sections — hidden when the feature
  is disabled by remote config.
- **Static pages:** about, privacy policy, terms.
- **Contact and social links:** support email/phone and the official social accounts, from remote
  config so they can change without a release; a row is hidden when its value is empty or invalid.
- **Account** (if the app has sign-in): profile, logout, delete account (see `auth-login`).
- **App version** from `package_info_plus` via a use case.

## Static content pages

One page widget for every slug (`/pages/{slug}`): title + body, skeleton while loading, retry on
error.

## Change app icon

A picker of icon options → app-wide Cubit → service → platform channel on Android and iOS (see
`android-native`, `ios-native`). Optionally reachable from a Home Screen long-press shortcut.
Adding a new icon is a native change.

---

Author: Ritik Patle · Copyright © 2026 Ritik Patle · Free to use under the [MIT License](../../../LICENSE).
