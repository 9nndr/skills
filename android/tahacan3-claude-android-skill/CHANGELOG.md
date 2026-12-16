# Changelog

All notable changes to this skill. Versions follow [Semantic Versioning](https://semver.org/): a new topic or script
is a minor version, a fix or wording change is a patch.

## [Unreleased]

### Added
- Lessons from building a real app on the starter: ticker loops hang `runTest`; telling a screen lock from
  leaving the app; hiding the bottom bar with an activity-scoped ViewModel; the full rebranding checklist; icon from a
  generated picture; bundled variable fonts; removing the sample Items feature.
- Landscape and emulator lessons: side navigation bar and two-column screens on a wide window,
  system-bar insets inside the scrolling column, scrolling dialogs, `animateContentSize` against layout jumps; rotating
  the emulator (auto-rotate off first), why `screencap` misses short animations, and testing time-based features
  when the clock cannot be changed.
- Building screens from generated art: asking for whole pieces on magenta, night versions, nine-slice boards,
  insets measured from the art, shortened long numbers; `NewApi` lint catching an API 34 date call; checking large
  values with a temporary build; `install -r --user 0` on phones with a second user.

## [1.7.0] - 2026-12-09

### Added
- Recipes: `onboarding.md` (welcome flow), `deep-links.md`, `widget.md` (Glance widget), `google-sign-in.md` and
  `hilt-migration.md`. Each was built on an app made from the starter; the notes in each file say what was run on an
  emulator and what was not (Google sign-in was not completed end to end, web links need a real domain).
- `references/design.md` and `/android:design`: decide color, type, shape, spacing and icon once, design the five
  states of every screen, store graphics, and a checklist to review screens on the emulator.
- `references/monetization-and-growth.md`: business models, Play's 2026 fee structure, taxes and payouts, store
  listing, listing experiments, ratings and retention.

## [1.6.0] - 2026-12-09

### Added
- `references/planning.md` and `/android:plan`: plan an app before building it (idea, users, competitors, features,
  money, privacy, milestones) and keep the result in `PLAN.md`.
- `references/policy-and-compliance.md`: Play policies with their dates (target API, developer verification,
  closed tests, 2027 changes), user data and consent, children, AI content, accessibility, privacy law per country.
- CI job that builds and tests an app made from the starter with `new_app.py`.

## [1.5.0] - 2026-12-09

### Added
- `templates/starter/`: a complete starter app (Compose, Material 3, type-safe navigation, Room with exported
  schemas, DataStore settings, light and dark theme, unit, Robolectric and Compose UI tests, R8 in release) that
  builds, passes its tests and lint, and walks cleanly on an emulator as generated.
- `scripts/new_app.py`: creates a new app from the starter with your package and name, CI workflow included.
- `recipes/`: seven feature recipes, each tried on an app made from the starter: search, swipe to delete with undo,
  bottom navigation, photo picker, daily reminder, CSV export and import, a second language.
- Commands `/android:new-app` and `/android:add-feature`.
- README section "Build an app with it".

### Fixed
- The directory edition's README showed `{why}` and `{covers}` instead of those sections.

## [1.4.2] - 2026-12-03

### Fixed
- CI guidance from running the template on a real app: `gradlew` stored without the executable bit (exit code 126),
  an App Link host default that fails lint in CI, and saving the Firebase secret from PowerShell.

## [1.4.1] - 2026-12-03

### Added
- Plugin icon, and a `directory` branch built by `tools/make_directory_branch.py` for the Claude plugin directory:
  the skill and references without the hook, scripts and agent, which the directory accepts only from verified
  organizations.
- `PRIVACY.md`: the plugin collects, stores and sends no data.

### Fixed
- The skill description is quoted, so YAML parsers do not misread the colon in it.

## [1.4.0] - 2026-12-03

### Changed
- The skill description now asks Claude to load the skill before answering any Android task or question. In the
  evals the skill loaded in 15 of 15 Android runs, up from 5 of 15, and stayed out of a non-Android question.

### Added
- `evals/`: six tasks for `claude plugin eval` (five Android tasks and one that should not load the skill), and
  the first results in the README.

## [1.3.0] - 2026-12-03

### Added
- `release-verifier` agent: builds the release variant, installs it on an emulator, walks the screens, scans logcat
  for crashes and R8 errors, measures cold start and returns a short report. Emulator only.

## [1.2.0] - 2026-12-03

### Added
- `ui_drive.py type` types any text on an emulator, including Turkish letters, accents and emoji, through the
  clipboard (`scripts/clip/Clip.java`); real phones still get ASCII only.
- `CHANGELOG.md`, `CONTRIBUTING.md` and a CI status badge.

## [1.1.0] - 2026-12-03

### Added
- `PreToolUse` hook (`hooks/adb_guard.py`) that refuses adb commands without a device, data-destroying adb commands
  on anything but an emulator, and Gradle `connected*AndroidTest` / `uninstall*` tasks while a phone is connected;
  asks before an install on a real phone.
- `ui_drive.py`: `type`, `scroll`, `scroll-to` and `key` commands.
- Repository CI: hook tests, manifest and link checks, ShellCheck and Python checks on Linux and macOS.

## [1.0.0] - 2026-12-02

First public release.

### Added
- `SKILL.md` with hard safety rules for real devices and workflows for a new app, a new feature, verifying a release
  build, installing on a phone and preparing a Play Store release.
- References: project setup, architecture and Room, DataStore, Hilt, networking, Compose UI, tablets and foldables,
  permissions, notifications and exact alarms, widgets, sign-in and sync, billing, testing, CI, performance and
  Crashlytics, R8, device testing, Play launch, security, Windows pitfalls.
- Scripts: `find_sdk.sh`, `sign_with_debug_key.sh`, `ui_drive.py`, `app_data.sh`, `test_report.py`.
- GitHub Actions template for Android apps.
- Claude Code plugin and marketplace manifests.

[Unreleased]: https://github.com/tahacan3/claude-android-skill/compare/v1.4.2...HEAD
[1.4.2]: https://github.com/tahacan3/claude-android-skill/compare/v1.4.1...v1.4.2
[1.4.1]: https://github.com/tahacan3/claude-android-skill/compare/v1.4.0...v1.4.1
[1.4.0]: https://github.com/tahacan3/claude-android-skill/compare/v1.3.0...v1.4.0
[1.3.0]: https://github.com/tahacan3/claude-android-skill/compare/v1.2.0...v1.3.0
[1.2.0]: https://github.com/tahacan3/claude-android-skill/compare/v1.1.0...v1.2.0
[1.1.0]: https://github.com/tahacan3/claude-android-skill/compare/v1.0.0...v1.1.0
[1.0.0]: https://github.com/tahacan3/claude-android-skill/releases/tag/v1.0.0
