# Changelog

All notable changes to FlutterYard are documented here.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project
adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html) as scoped for a skills kit
in [`docs/releasing.md`](docs/releasing.md).

## [Unreleased]

### Added

- `docs/pipelines/` — end-to-end walkthroughs of a single skill's flow, annotated with the hooks
  that fire underneath it and the gates that have to settle: `onboard.md`,
  `figma-to-widget.md`, `motion-from-video.md` and `feature.md`. Complements the sequence
  diagrams in `docs/how-it-works.md` rather than repeating them.
- CI now gates `dart format` on the three Dart sources, so formatting stays
  consistent rather than drifting between contributors. The step first asserts
  each path exists: `dart format` exits 0 when given a path that does not, so a
  rename would otherwise turn the gate into a no-op that always passes.

### Changed

- `check_widgets.dart`, `check_layers.dart` and `serve.dart` reformatted with
  `dart format` (Dart 3.12 tall style). No behaviour change — the widget-checker
  fixture self-test passes identically in both directions.

### Fixed

- `docs/releasing.md` did not mention that selecting *GitHub Actions* as the
  Pages source creates a `github-pages` environment restricted to the default
  branch, so the first tag-triggered deploy fails after `build` succeeds. The
  first-release setup now covers adding the `v*` tag policy.
- `CONTRIBUTING.md` told contributors to run `dart analyze shared/scripts viewer`,
  which fails: that path includes the deliberately-malformed fixtures.

## [0.1.1] - 2026-09-09

### Fixed

- `fy_enforce` interpolated `"$@"` into a larger string, which splits into one
  argument per parameter. Because `fy_note` joins with `"$*"`, single-argument
  call sites worked, but any call with two or more would have silently dropped
  the Cursor explanation. (shellcheck SC2145)
- Two unreachable `case` alternatives in `observe-command.sh` — `"maestro test"`
  is already matched by `"maestro "`, and `"fvm flutter test"` by
  `"flutter test"`. Command classification is unchanged. (shellcheck SC2221/SC2222)

### Changed

- GitHub Actions bumped to current majors: `checkout` v7, `configure-pages` v6,
  `upload-pages-artifact` v5, `deploy-pages` v5.
- `plugin.json`'s `homepage` and `repository` now use the repository's real
  casing, `FlutterYard`. GitHub redirected the lowercase form, but those URLs
  are shown to anyone browsing the plugin listing.

## [0.1.0] - 2026-09-08

First public release.

### Added

- **16 skills** — `onboard`, `design-system`, `architecture`, `state-management`, `feature`,
  `figma-to-widget`, `figma-to-screen`, `widget-craft`, `motion-from-video`, `widgetbook`,
  `maestro`, `golden-tests`, `test-strategy`, `code-review`, `perf-audit`, `release`.
  Each ends in a machine-checkable gate rather than a claim.
- **7 agents** — `flutter-architect`, `flutter-engineer`, `flutter-ui-engineer`,
  `flutter-motion-engineer`, `flutter-test-engineer`, `flutter-reviewer`, `flutter-perf-engineer`.
  Build agents cannot review their own work; the boundary is written into each agent file.
- **8 hooks** — `dart-format-analyze`, `block-generated-edit`, `require-story-for-widget`,
  `session-profile-check`, `stop-gate`, `observe-command`, `widget-structure`, `widget-gate`.
  The deterministic layer, wired for both harnesses from one set of scripts.
- **Dual-harness support** — Claude Code (plugin) and Cursor (`tools/install-cursor.sh`). Skills
  and agents are byte-identical; only the hook wiring differs, via one adapter in `hooks/_lib.sh`.
- **Run viewer** — `viewer/serve.dart` + `viewer/app.html`, a zero-dependency gate board fed by
  `.flutteryard/run/events.jsonl`. `FY_TELEMETRY=0` disables the event stream.
- **`shared/scripts/check_widgets.dart`** — pure `dart:io` structural checker for one-widget-per-file,
  widget-returning helpers, orphan private widgets, missing stories and missing goldens, with
  `good/` and `bad/` fixtures.
- **`shared/analysis_options.flutteryard.yaml`** — the lint baseline the kit's opinions are attached to.
- **Documentation site** — `site/index.html` and `site/docs.html`, self-contained single files
  published to GitHub Pages on each release tag.
- MIT license, contribution guide, security policy, and CI covering shell lint, JSON manifests,
  Dart analysis, the widget-checker fixtures, and a Cursor install smoke test.

[Unreleased]: https://github.com/KarimEbrahemAbdelaziz/FlutterYard/compare/v0.1.1...HEAD
[0.1.1]: https://github.com/KarimEbrahemAbdelaziz/FlutterYard/compare/v0.1.0...v0.1.1
[0.1.0]: https://github.com/KarimEbrahemAbdelaziz/FlutterYard/releases/tag/v0.1.0
