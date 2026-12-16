# Changelog

Notable changes to the `mobile-release` plugin. Versions match `.claude-plugin/plugin.json`.

The dates below are development dates — this repository was private until its first public release,
so nothing before that point was ever installable by anyone outside the org.

## 0.3.0 — 2026-08-06

The first public release. Everything before this point was private.

### Added

- `CONTRIBUTING.md`, which says what the most useful contribution actually is: a store rule that
  changed, with the first-party source and the date it was read. Also documents the confidence-mark
  system as mandatory, the skill-authoring conventions, the no-vendoring rule for companion listings,
  and the three checks to run before opening a pull request.
- `SECURITY.md`. This repository ships no runtime code, so it states where the real surface is instead:
  guidance that would lead someone to leak a release credential is a security bug here, as is
  `mobile-release-doctor` ever printing key material rather than presence. Third-party companion
  skills are explicitly out of scope — we do not audit them.
- Three issue templates matching the three things that actually go wrong: a stale claim (which
  requires a first-party URL and a read date, because a correction without one cannot be marked
  `[verified]`), a bug, and a companion-listing change. Both report paths warn against pasting a real
  credential.
- A `## Contents` block in all twelve `SKILL.md` files. Several of these run past 300 lines and were
  navigable only by scrolling; the block lists every section with a working anchor.
- `swift-ios-release-skills` in `docs/companion-skills.md` and the marketplace — seven release-adjacent
  skills curated from [dpearson2699/swift-ios-skills](https://github.com/dpearson2699/swift-ios-skills):
  `storekit`, `ios-localization`, `app-clips`, `device-integrity`, `metrickit`,
  `debugging-instruments`, `ios-simulator`. Chosen on one rule — release-adjacent, and not already
  covered by an entry on that page. Nothing is vendored; the skills are fetched from the author's
  repository at install time, as with every other listing.
- An install path for agents other than Claude Code, via the
  [`skills` CLI](https://github.com/vercel-labs/skills) and the
  [Agent Skills](https://agentskills.io) standard. The twelve skills are portable; the six slash
  commands and `mobile-release-doctor` are Claude Code plugin features and do not travel.
- This changelog.

### Changed

- `docs/companion-skills.md` now states that licenses across the listed plugins are not uniform.
  Thirteen of the fourteen third-party listings are MIT; `swift-ios-release-skills` is PolyForm
  Perimeter 1.0.0 — source-available, with a noncompete clause — and is labelled as such wherever
  it appears.

## 0.2.0 — 2026-08-06

### Added

- Six slash commands over the existing skills: `bootstrap`, `doctor`, `screenshots`, `preflight`,
  `ship-beta`, `ship-release`. Each is explicit about its preconditions, what it writes to disk, and
  where it stops and hands back to a person.
- `release-automation`, the twelfth skill: the automate/human split. Which release steps an agent may
  do unattended, which need a named credential first, and which are permanently human-only because
  they need a browser, a legal identity, a payment, or a Console form with no API.
- `bin/mobile-release-doctor`, a standalone `sh` script that reports host, toolchain, project type,
  credential **presence**, and CI secret names. It never prints a credential's contents.

## 0.1.0 — 2026-08-05

### Added

- Nine skills covering the release leg on both platforms: `android-cli`, `android-build-sign`,
  `play-store-publish`, `play-store-listing`, `ios-build-sign`, `app-store-publish`,
  `app-store-review`, `store-screenshots`, `store-preview-videos`.
- `apple-docs` — reading Apple developer documentation, WWDC sessions, and sample code from the
  terminal instead of guessing at an API.
- `ship-from-scratch` — the order to do everything in, for a greenfield iOS + Android app.
- Confidence marks (`[verified]` / `[snippet]` / `[unverified]`) with a source date on every factual
  claim about a store's rules, so a stale figure is visible rather than trusted.
- `.gitignore` covering the signing material and credentials these skills tell people to create, so a
  copy/paste into the repository root cannot be committed.
