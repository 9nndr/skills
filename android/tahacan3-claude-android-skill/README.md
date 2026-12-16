# claude-android-skill

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Release](https://img.shields.io/github/v/release/tahacan3/claude-android-skill)](https://github.com/tahacan3/claude-android-skill/releases)
[![Check](https://github.com/tahacan3/claude-android-skill/actions/workflows/check.yml/badge.svg)](https://github.com/tahacan3/claude-android-skill/actions/workflows/check.yml)

**One skill that takes Claude Code through the whole life of a native Android app** (Kotlin, Jetpack Compose):
from the first idea to a Google Play release and the revenue after it.

| Stage | What it gives Claude |
| --- | --- |
| Build | A tested starter app, a script that makes it yours, and recipes for common features (search, tabs, photos, reminders, CSV, languages, onboarding, deep links, widget, sign-in, Hilt) |
| Fit | Android rules that hold in release builds and on real devices; design decisions, accessibility, tablets, dark theme, localization, privacy by design |
| Comply | Play policies with their dates, developer verification, user data and children's rules, privacy law per country, launch checklist, security scanners |
| Earn | Choosing a business model, Play fees and taxes, store listing and A/B tests, Play Billing, a backend that keeps paid API keys off the phone |
| Protect | A hook and safe-testing rules that keep destructive adb commands off your phone and your data intact |

It is distilled from shipping a real app end to end, and most rules come with the bug that taught them. The goal is
for it to cover everything a new Android app needs; more feature recipes are added as they are tested.

![Installing the plugin in Claude Code](assets/demo.gif)

## Install

In Claude Code:

```
/plugin marketplace add tahacan3/claude-android-skill
/plugin install android@claude-android-skill
```

Or clone it into your skills directory, where Claude Code loads it as a local plugin:

```bash
git clone https://github.com/tahacan3/claude-android-skill ~/.claude/skills/claude-android-skill
```

Claude uses it automatically when a task involves an Android app; you can also call the skill by name.

## Build an app with it

It does not only stop mistakes; it gives Claude tested building blocks to start from:

```
/android:plan a notes app for students
/android:new-app my-notes a list of notes with a title and a short text, and a settings screen
/android:add-feature search
```

`/android:new-app` asks for the app's name and package, then creates the project from a starter app that already
builds, passes its tests and lint, and runs on an emulator: Compose screens with navigation, a Room database, DataStore
settings, light and dark theme, unit and UI tests, R8 in release and a CI workflow. Claude then reshapes it into
your app step by step, running the tests after each one.

`/android:add-feature` adds a common feature from a recipe that was tried on an app made from the starter: search,
swipe to delete with undo, bottom navigation, photo picker, daily reminder, CSV export and import, or a second
language. Each recipe brings its code, its tests and the steps to check it on an emulator.

## Why

Things that went wrong without these rules, and that the skill now catches:

- **Google sign-in worked in debug and failed only in release.** R8's resource shrinking deleted a string that was
  looked up by name. Nothing crashed; it only logged an error.
- **Background work silently never ran** in the release build, because R8 removed a constructor WorkManager creates
  by reflection.
- **A reminder never came back after the user granted notifications**: it had been recorded as "sent" while the
  permission was off.
- **Sync never uploaded old rows**, because `0` was used for "never synced" and `0 == 0` looked like "already
  uploaded".
- **Installing over a different signature** tempts an agent to uninstall first, which deletes the user's data. The
  skill forbids destructive adb commands on a real phone and makes every adb call name its device.

## Does it help?

`evals/` holds six tasks run with `claude plugin eval`, each with and without the plugin, three times, graded by an
LLM judge against written criteria. Run on 2026-12-03 with Claude Sonnet:

| Task | With the plugin | Without |
| --- | --- | --- |
| Run instrumented tests with a phone and an emulator connected | 3/3 | 0/3 |
| Install a release build over a debug build on your phone | 3/3 | 0/3 |
| Old Room rows never sync | 3/3 | 0/3 |
| Exact daily reminders on Android 14+ for a Play Store app | 3/3 | 2/3 |
| Sign-in works only in debug (R8 resource shrinking) | 3/3 | 3/3 |
| Plain Python question (the skill should stay out) | 3/3, not loaded | 3/3 |

With the 1.4.0 description, Claude loaded the skill in all 15 Android runs (5 of 15 with the earlier description) and
still left it alone for the Python question.

Without the plugin, answers suggested `adb uninstall` on the user's phone to fix a signature mismatch and a plain
`connectedAndroidTest` that would wipe the app's data on the connected phone. Small sample, one model; run
`claude plugin eval .` to reproduce.

## What it covers

- A tested starter app: Compose, navigation, Room, DataStore settings, light and dark theme, unit and UI tests, R8
  and CI, building and passing lint as generated
- Feature recipes with code, tests and an emulator check: search, swipe to delete with undo, bottom navigation,
  photo picker, daily reminder, CSV export and import, a second language, welcome screens, deep links, a home screen
  widget, Google sign-in, moving to Hilt
- Planning before code: idea, users, competitors, features, money, privacy and milestones in a one-page `PLAN.md`
- Design: one set of decisions for color, type, shape, spacing and icon, the five states of every screen, store graphics, and a checklist to review screens
- Commands: `/android:plan` plans an app, `/android:design` picks its look, `/android:new-app` starts it from the starter, `/android:add-feature` adds a recipe
- Project setup: Gradle Kotlin DSL, version catalog, build types, local configuration, dependency constraints
- Architecture: pure Kotlin rules, one repository, a manual DI container (and when to move to Hilt), Room and tested migrations, DataStore
  settings, shared Flows
- Networking: Retrofit or Ktor with OkHttp and kotlinx.serialization, errors as values, offline first, MockWebServer
- Compose UI: localization and plurals, locale-aware text, transitions, themes, tablets and foldables, contrast, motion
- Runtime permissions: when to avoid them, the rationale and settings flow, location, foreground service types
- Notifications, exact alarms under Doze, boot rescheduling, notification actions and inline replies, FCM
- Glance widgets
- Google sign-in with Credential Manager, Firestore sync that survives offline devices, account deletion
- A backend for paid APIs: token verification, server-side entitlement checks, atomic rate limits
- Play Billing subscriptions, trials and server verification
- Making money and finding users: business models, Play fees, taxes, store listing, A/B tests, ratings, retention
- Unit tests with Robolectric, Compose UI tests, instrumented tests, coroutine test pitfalls, lint
- CI with GitHub Actions (a ready workflow in `skills/android/templates/`)
- Performance and stability: startup, Baseline Profiles, jank, ANRs, LeakCanary, Crashlytics
- R8 and resource shrinking failures and keep rules, local release signing, small debug APKs
- A `release-verifier` agent that checks a release build on an emulator and returns a short report
- Emulator and phone testing over adb: UI driving by text, screenshots, logcat scans, app data backup, time travel
- Google Play launch checklist, security scanners, backup rules, privacy texts
- Staying compliant: Play policy dates, target API, developer verification, user data, children, AI content, privacy law per country
- Windows and Git Bash pitfalls

## Layout

```
.claude-plugin/              plugin and marketplace manifests
hooks/adb_guard.py           PreToolUse hook that keeps destructive adb and Gradle commands off real phones
commands/plan.md             /android:plan: plan an app and write PLAN.md
commands/design.md           /android:design: choose the look and apply it to the starter theme
commands/new-app.md          /android:new-app: a new app from the starter
commands/add-feature.md      /android:add-feature: add a recipe to an app
agents/release-verifier.md   agent that builds, installs and walks a release build on an emulator and reports
tests/                       hook tests and repository checks (run in CI)
assets/demo.gif              the animation at the top of this page
skills/android/
  SKILL.md                   entry point: when to use, hard safety rules, workflows, index
  references/*.md            one topic per file, loaded only when needed
  scripts/find_sdk.sh        locate SDK, adb, emulator, build-tools, JDK (prints exports)
  scripts/sign_with_debug_key.sh   zipalign + sign an unsigned release APK with the debug keystore
  scripts/ui_drive.py        tap/wait by visible text, screenshots, logcat crash scan
  scripts/app_data.sh        back up / restore a debuggable app's data on an emulator
  scripts/test_report.py     totals for JUnit XML results and lint reports
  scripts/new_app.py         create a new app from the starter with your package and name
  templates/android-ci.yml   GitHub Actions workflow: unit tests, lint, debug build
  templates/starter/         complete starter app (Compose, Room, DataStore, tests, R8)
  recipes/*.md               feature recipes: code, tests and an emulator check
```

Requirements for the scripts: bash (Git Bash on Windows), Python 3.8+, the Android SDK (platform-tools, emulator,
build-tools) and a JDK (Android Studio's bundled `jbr` works).

## Safety

The skill tells Claude to address every adb command to an explicit device serial, never to uninstall or clear data
on a real phone, to test every build on an emulator first, and to ask before installs, deploys, store uploads and paid
API calls. `app_data.sh restore` refuses non-emulator serials.

Installed as a plugin, it also adds a `PreToolUse` hook (`hooks/adb_guard.py`) that enforces this before a command
runs:

- refuses adb commands that act on a device without naming one
- refuses `uninstall`, `pm clear`, `rm`, `settings put` and similar on anything that is not an emulator
- asks you before an install on a real phone, and refuses one without `-r` (which would lose your data)
- refuses Gradle's `connected*AndroidTest` and `uninstall*` tasks while a phone is connected, unless
  `ANDROID_SERIAL` points at an emulator (they uninstall the app from every device when they finish)

The hook reads the command text, so it can miss a command assembled at run time. It needs Python 3; without it,
the hook does nothing.

## Status

Written in December 2026. Library versions in the examples are from that time; Play policies change often, so the
launch checklist names what to check rather than promising current rules. The scripts were developed on Windows with
Git Bash; macOS and Linux paths are handled but less tested. Issues and pull requests are welcome: see [CONTRIBUTING.md](CONTRIBUTING.md), and
[CHANGELOG.md](CHANGELOG.md) for what changed in each version.

## License

MIT License - see [LICENSE](LICENSE). Free to use, modify, and distribute. The only requirement is including the
license notice.
