# Flutter skills

Reusable guides for building Flutter apps with MVVM, flutter_bloc and clean layers. An AI coding
assistant (or a person) picks the skill that matches the task. Each `SKILL.md` stands on its own:
a short description at the top (used to decide when it applies), a **Look first** step to find the
project's own conventions in the code, then the rules. No other documents are needed.

Grouped in the order an app is built and used — start with `app-essentials` for a new app or a
pre-release audit.

## 1. App baseline — in the order users meet it

| Skill | Covers |
|---|---|
| `app-essentials` | Must-have checklist: offline gate, localization, exit dialog, maintenance, updates, legal, deletion, permissions |
| `splash-launch-gate` | One launch screen, splash page, maintenance / forced / optional update |
| `onboarding` | Language picker, optional interest picker, intro slides, hand-over to the app |
| `auth-login` | OAuth 2 / PKCE login, secure token storage, refresh rotation, request queue during refresh |
| `app-shell-navigation` | Top-level sections, tabs/rail/drawer, optional action menu, offline gate, exit dialog, app-wide overlays that fade and stop being tappable when covered |
| `routing-deep-links` | Named routes, pushed pages, one link handler for every kind of link |
| `push-notifications` | firebase_messaging, flutter_local_notifications, tap routing |
| `settings-screen` | Theme/language toggles, legal and static pages, contact and social links, account, app-icon picker |

## 2. Data, lists and offline

| Skill | Covers |
|---|---|
| `networking-api` | dio, app vs external client, net_inspector / alice, connectivity_plus, xml, http_mock_adapter, user-facing vs technical error detail |
| `api-contract-alignment` | Matching DTOs to real API data, mock = real shape, backend change requests |
| `http-inspector` | net_inspector (recommended), Alice and other HTTP inspectors/loggers in development and staging only; never in production builds |
| `pagination` | page/per_page, has-more rule, PagedList, load-more state, footer and retry, include= blocks |
| `local-storage` | shared_preferences, sqflite, path, caching |
| `remote-config` | firebase_remote_config keys, defaults, realtime updates |
| `search` | Debounced search, filter chips, stale results |
| `repeated-api-calls` | One call in flight per action, double-tap/debounce guards, no automatic retry loops, stale responses |

## 3. Screens and experience

| Skill | Covers |
|---|---|
| `ui-layout-widgets` | Layouts, overflow fixes, icons, flutter_svg, per-section shimmer skeletons, adaptive empty/error messages, overlapping/floating widgets, lottie, HTML content |
| `localization-theming` | ARB/intl text, runtime language switch, colours, light/dark, fonts |
| `accessibility-inclusion` | Semantics, tap targets, contrast, reduced motion, low-end devices |
| `animations-performance` | Motion, TickerMode, jank, memory, isolates |
| `images-video-webview` | cached_network_image, flutter_avif, video_player, chewie, webview_flutter |
| `links-sharing-device-info` | url_launcher, share_plus, package_info_plus, device_info_plus, uuid, platform channels |
| `app-tour` | First-run tour with showcaseview |

## 4. Architecture

| Skill | Covers |
|---|---|
| `architecture-mvvm` | Layers, feature folders, what may import what, Either/Failure, nullable DTOs |
| `state-management-bloc` | Cubits/ViewModels, equatable states, providing Cubits, bloc_test |
| `dependency-injection` | get_it, injectable, build_runner |
| `modular-architecture` | Features as modules, one-way dependencies, how features talk, scaling, coupling checks |
| `single-source-of-truth` | One owner per fact (state, data, config, generated files); syncing copies that must exist |

## 5. Shipping and platforms

| Skill | Covers |
|---|---|
| `firebase-core-analytics-crashlytics` | firebase_core per flavor, analytics, crashlytics |
| `flavors-environments` | development / staging / production, entry points, dart-defines |
| `android-native` | MainActivity, splash theme, platform channels, Gradle, signing |
| `ios-native` | AppDelegate, alternate icons, quick actions, schemes, Firebase per flavor, push |
| `shorebird-release` | Patchable changes (Dart and assets), Shorebird releases and patches, percentage rollouts, release builds |

## 6. Process and quality

| Skill | Covers |
|---|---|
| `security` | App security plus git hooks, payload guards, secret and code scanning |
| `testing` | flutter_test, mocktail, bloc_test, http_mock_adapter, overlap/hit-testing, null-field input, release checks |
| `code-quality-review` | Naming, widgets, async, Dart 3, comments, lints, review process |
| `git-branches-workflow` | Branches, promotion, what never leaves development, commit rules |

---

Author: Ritik Patle · Copyright © 2026 Ritik Patle · Free to use under the [MIT License](../../LICENSE).
