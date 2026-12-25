---
name: app-essentials
description: The baseline every production Flutter app should have, and when each item applies — network checker / offline gate for online-only apps, localization when more than one language, back-to-exit dialog, maintenance mode, forced and optional updates, light/dark theme, loading/empty/error states, crash reporting, privacy and legal links, account deletion, permission rationale, push opt-in, session expiry, deep links, app version, accessibility and more. Use when starting a new app, auditing an app before release, or deciding whether a must-have behaviour is missing.
---

# App essentials

A checklist of behaviours users and app stores expect. Not every app needs every item: each row
says **when** it applies. Detailed rules live in the skill named in the last column.

## Look first

Go through the tables and check what the app already has: the app root (`MaterialApp`, root
providers, overlays), the splash/launch flow, the shell, Settings, and the remote-config defaults.
Note what is missing and what the app needs, and confirm with the user before adding anything that
needs a new package or a native change (it also needs a store release).

## Start-up and app state

| Essential | Needed when | What it does | Details |
|---|---|---|---|
| Launch screen + splash | Always | One native launch screen matching the theme, a short Flutter splash, then the right first screen | `splash-launch-gate` |
| Maintenance mode | The backend can go down for planned work | Remote config switch + message; a full-screen page instead of the app, re-checked live | `splash-launch-gate`, `remote-config` |
| Forced update | Old versions can break (API changes, security fixes) | Minimum version from remote config; a blocking page with only "Update" (opens the store) | `splash-launch-gate` |
| Optional update | Always, once released | Latest version from remote config; a dismissible dialog once per version | `splash-launch-gate` |
| Network checker / offline gate | The app is **online-only** (nothing useful offline) | App-wide connectivity Cubit; a blocking dialog or page while offline that clears itself when back online | `app-shell-navigation`, `networking-api` |
| Offline banner + cache | The app has content worth showing offline | Cached last data; a small "offline" banner instead of blocking | `local-storage`, `networking-api` |
| Back-to-exit confirmation | Android, and back from the first screen would close the app | `PopScope` on the shell: return to the first tab first, then confirm (dialog or "press back again") | `app-shell-navigation` |
| First-run onboarding | The app needs a choice (language, interests) or a short explanation | Shown once, never reachable with Back | `onboarding` |
| Refresh on resume | Content goes stale while the app is in the background | Re-check data and remote config when the app returns to the foreground after a while | `remote-config` |

## Content and UI

| Essential | Needed when | What it does | Details |
|---|---|---|---|
| Localization | More than one language now **or planned**; even single-language apps keep text in ARB files | ARB + gen-l10n, runtime switch, per-script fonts, right-to-left if needed | `localization-theming` |
| Light and dark theme | Always | Theme from the system with an in-app override; no hardcoded colours | `localization-theming` |
| Loading, empty and error states | Every screen that loads data | Skeletons, real empty states, inline retry; one failing section never breaks the page | `ui-layout-widgets` |
| Pagination | Any list that can grow | Load more near the end, footer with retry | `pagination` |
| Pull-to-refresh | Any screen showing server data | Reloads every section; keeps data if the refresh fails | `ui-layout-widgets` |
| Accessibility | Always | Semantics, 48 px targets, text scaling, contrast, reduced motion | `accessibility-inclusion` |
| Screen sizes | Always | Works on small and large phones; tablets/landscape decided up front | `ui-layout-widgets` |

## Accounts and data (when the app has sign-in)

| Essential | Needed when | What it does | Details |
|---|---|---|---|
| Secure login | The app has accounts | OAuth 2 / PKCE, tokens in secure storage, refresh handling | `auth-login` |
| Session expiry | Tokens can expire or be revoked | Refresh silently; when the refresh token has expired, clear all user data and caches, keep device settings, and return to login once with a short message | `auth-login` |
| Logout | The app has accounts | Same sign-out path: clears tokens and every user-specific cache; Back can't return | `auth-login` |
| In-app account deletion | Users can create an account (an App Store and Google Play requirement) | A reachable "Delete account" flow that deletes server-side data | `auth-login` |

## Platform, store and trust

| Essential | Needed when | What it does | Details |
|---|---|---|---|
| Privacy policy and terms | Always (store requirement) | Links in Settings (and at sign-up); content from the server | `settings-screen` |
| About / contact / support | Always | About page, contact email or form, social links if any | `settings-screen` |
| App version | Always | Version + build shown in Settings (helps support) | `settings-screen` |
| Crash reporting | Always in release builds | Crashlytics with symbols uploaded for every release | `firebase-core-analytics-crashlytics` |
| Analytics | The team needs usage data | Typed events without personal data; consent where the law requires it | `firebase-core-analytics-crashlytics` |
| Permission rationale | Any runtime permission (camera, location, notifications, photos) | Explain before the OS prompt; handle "denied forever" with a link to system settings | `security` |
| Push notifications | The app sends pushes | Ask at a meaningful moment (not at launch); Android 13+ and iOS opt-in; taps route through the link handler | `push-notifications` |
| Deep links | Content is shared outside the app | Verified links on both platforms, opened after start-up completes | `routing-deep-links` |
| Share | Content is worth sharing | Share sheet with a link that opens the app | `links-sharing-device-info` |
| Tracking consent (iOS ATT) | The app tracks users across other companies' apps or sites (e.g. some ad SDKs) | Ask before tracking; works when refused | `security` |
| Store privacy forms | Always | Play Data safety and App Store privacy labels match what the app really collects | `security` |
| Rate the app | Optional, once the app is stable | In-app review prompt after a positive moment, rarely | — (needs a package) |

## Build and release

| Essential | Needed when | What it does | Details |
|---|---|---|---|
| Environments | Always | development / staging / production flavors with separate backends and Firebase projects | `flavors-environments` |
| Remote kill switches | Features that may need turning off without a release | Remote-config flags with safe built-in defaults | `remote-config` |
| Over-the-air patches | The team ships Dart fixes between store releases | Keep changes patchable (Dart and assets); know what needs a store release | `shorebird-release` |
| Release hygiene | Always | Signing, versioning, obfuscation + symbols, no debug tools or secrets in release | `shorebird-release`, `security` |
| Tests before release | Always | Unit, ViewModel and widget tests; screens at small/large sizes, both themes, every language | `testing` |

## Rules

- Add an item only when its "needed when" applies; say so in the summary when one is skipped on
  purpose (e.g. "offline gate not added: the app works offline").
- Everything user-facing is localized and works in light and dark mode.
- Dialogs and gates are mounted once (app root or shell), never per screen, and never stack: one
  blocking state at a time, in this order — maintenance, forced update, offline, everything else.
- Messages and switches that may change without a release (maintenance text, minimum version,
  feature flags, support links) come from remote config with built-in defaults.

---

Author: Ritik Patle · Copyright © 2026 Ritik Patle · Free to use under the [MIT License](../../../LICENSE).
