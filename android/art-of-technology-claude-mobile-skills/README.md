# mobile-release

**Take a working mobile app and get it signed, uploaded, and live on the App Store and Google Play —
without an agent guessing at the parts that get you rejected.**

[![license](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![iOS](https://img.shields.io/badge/iOS-App%20Store-black?logo=apple&logoColor=white)](#ios)
[![Android](https://img.shields.io/badge/Android-Google%20Play-3DDC84?logo=android&logoColor=white)](#android)
[![Claude Code](https://img.shields.io/badge/Claude%20Code-plugin-D97757?logo=anthropic&logoColor=white)](#claude-code)
[![Agent Skills](https://img.shields.io/badge/Agent%20Skills-standard-3FB950)](#other-agents)
[![stars](https://img.shields.io/github/stars/Art-of-Technology/claude-mobile-skills?style=flat&color=555)](https://github.com/Art-of-Technology/claude-mobile-skills/stargazers)

The build tooling is well covered elsewhere. What agents consistently get wrong is the **release
leg** — keystores and provisioning profiles, what `android describe` actually returns, which
screenshot sizes App Store Connect will accept this month, why a Play track promotion 403s, and which
of the twelve things you just did was the one that triggered the rejection.

**12 skills · 6 slash commands · both stores · one `sh` script that never prints a secret.**

## Contents

- [Why this exists](#why-this-exists)
- [Quick start](#quick-start)
- [Install](#install)
- [What it actually produces](#what-it-actually-produces)
- [Commands](#commands)
- [Skills](#skills)
- [Companion skills](#companion-skills)
- [Requirements](#requirements)
- [How it behaves](#how-it-behaves)
- [On accuracy](#on-accuracy)
- [A note on credentials](#a-note-on-credentials)
- [Contributing](#contributing)
- [Security](#security)
- [License](#license)

## Why this exists

Ask a capable agent to ship your app and it will write a plausible `xcodebuild -exportArchive`
invocation, produce an `.ipa` that is not distribution-signed, and tell you it succeeded. Or it will
upscale a 6.1" screenshot to fill a 6.9" slot — which both stores either reject or visibly degrade —
instead of capturing on the device that slot is for. Or it will declare `QUERY_ALL_PACKAGES` and never
mention that Play requires a declaration form for it.

None of that is a reasoning failure. It is a **facts** failure — the specific, dated, frequently
changing rules of two store pipelines that no model has reliably memorised, and that mostly do not
appear in the code it can read. These skills carry those facts, with the source and the date they were
read, and they say plainly when a step needs a person instead of pretending it can be automated.

## Quick start

Pick the one that matches where you are:

| You are… | Run |
| :--- | :--- |
| Starting a mobile app from nothing | `/mobile-release:bootstrap` — and read the `ship-from-scratch` skill first; the advice that matters most can only be acted on early |
| Holding a working app, never shipped | `/mobile-release:preflight` — no credentials needed, tells you what would reject you |
| Something in the release is broken | `/mobile-release:doctor` — read-only, reports what is installed, present, and misconfigured |
| Ready to put a build in front of testers | `/mobile-release:ship-beta` |
| Going to production | `/mobile-release:ship-release` |

`preflight` and `doctor` need **no store credentials at all**, which makes them the two things worth
running in the first minute.

## Install

### Claude Code

```
/plugin marketplace add Art-of-Technology/claude-mobile-skills
/plugin install mobile-release@art-of-technology
```

The first command registers this repo as a marketplace named `art-of-technology`. The second installs
the `mobile-release` plugin from it. Skills and commands are then invocable as `/mobile-release:<name>`,
and Claude loads the skills automatically when a task matches.

### Other agents

The twelve skills follow the open [Agent Skills](https://agentskills.io) standard — a `SKILL.md` with
`name` and `description` frontmatter — so they are not Claude-specific. Install them into any agent the
[`skills` CLI](https://github.com/vercel-labs/skills) supports (Codex, Cursor, Copilot, OpenCode, and
others):

```bash
npx skills add Art-of-Technology/claude-mobile-skills --list   # see what is in here
npx skills add Art-of-Technology/claude-mobile-skills          # pick interactively
npx skills add Art-of-Technology/claude-mobile-skills --skill ios-build-sign --skill app-store-publish
```

**What does not travel:** the six slash commands and the `mobile-release-doctor` executable are Claude
Code plugin features, not skills. On another agent you get the twelve skills and drive them yourself —
which is most of the value, since the commands are orchestration over the same content. Skills that
shell out (`xcodebuild`, `gradle`, `fastlane`, `adb`) need whatever agent you use to have a shell.

## What it actually produces

Not prose about your project. A verdict you can act on, with a file and a line for every finding.

**`mobile-release-doctor`** — real output, abridged. It reports credential **presence** and CI secret
*names*; it never prints a value:

```
== iOS toolchain ==
OK       xcodebuild — /usr/bin/xcodebuild
MISSING  xcbeautify — optional — pretty xcodebuild logs
INFO     Xcode 26.6 Build version 17F113

== iOS credentials (presence only) ==
MISSING  no Apple Distribution identity in the keychain — release signing will fail
         (Apple Development is not enough)
MISSING  no AuthKey_<KEYID>.p8 in ~/private_keys, ~/.private_keys, or
         ~/.appstoreconnect/private_keys — altool locates the key by ID from these directories only
MISSING  $ASC_ISSUER_ID is unset — App Store Connect issuer ID

== Verdict ==
OK       iOS: this host can produce an .ipa
MISSING  Android: this host cannot run a Gradle release build
INFO     Presence is not validity. A key that exists can still be revoked, wrong-scoped, or
INFO     un-invited. Run the per-credential verification commands in
INFO     skills/release-automation/references/credentials.md §3 before trusting any OK above.
```

**`/mobile-release:preflight`** — the shape every audit skill emits. One verdict table, then the BLOCK
items with the exact fix. A single **BLOCK** means do not submit:

| # | Area | Verdict | Finding |
|---|---|---|---|
| 1 | Executable checks | **BLOCK** | `AVCaptureDevice` linked, no `NSCameraUsageDescription` |
| 2 | Assets and metadata | RISK | iPad declared, no 13" screenshots uploaded |
| 3 | Privacy declarations | **BLOCK** | `PrivacyInfo.xcprivacy` missing `NSPrivacyAccessedAPICategoryUserDefaults` |
| 4 | Guideline exposure | RISK | Account creation exists, no in-app deletion (5.1.1(v)) |
| 5 | App Review notes | **BLOCK** | No demo account set; the app is behind a login wall |

> **1. Camera used with no purpose string.** `Sources/Scanner/ScannerView.swift:41` calls
> `AVCaptureDevice.requestAccess`. `MyApp/Info.plist` declares no camera key, so the app terminates the
> first time a user taps Scan.

**A release run** separates what it did from what only you can do — no step is quietly skipped or
quietly performed:

```
Done unattended (AUTO)         versionCode 143 · app-release.aab 18.4 MB · mapping + symbols kept
Blocked on a credential        Play upload needs SERVICE_ACCOUNT_JSON — not set, none on disk
Yours only (HUMAN)             Data safety form omits the advertising ID; the build includes
                               play-services-ads:23.x. Answer sheet written to disk — paste it in.
Awaiting approval (GATE)       nothing. Production is a separate decision; no track was touched.
```

## Commands

Each is explicit about its preconditions, what it writes to disk, and where it stops and hands back
to you.

| Command | What it does | Credentials | Uploads |
| :--- | :--- | :---: | :---: |
| `/mobile-release:doctor` | Diagnoses a broken or absent release setup: what tooling is installed, which credentials are present and which are actually valid, what is misconfigured, what is missing. Read-only. | none | no |
| `/mobile-release:preflight` | Runs the App Store and Play submission audits against the real project and reports BLOCK, RISK, or CLEAR per section with a fix and a file/line for each finding. | none | no |
| `/mobile-release:bootstrap` | Sets up a project's release plumbing from nothing — detects the project type, creates or locates the signing material, writes the CI workflows and fastlane config, and stops at each step that needs a person. | some | no |
| `/mobile-release:screenshots` | Regenerates the full store screenshot set for both platforms at the exact pixel dimensions each slot accepts, from a reproducible device state, and measures every output. Never upscales a capture to reach a target size. | none | no |
| `/mobile-release:ship-beta` | Builds, signs, verifies, and uploads a beta to TestFlight internal and/or the Play `internal` track. Validates before uploading and stops before anything externally visible. | yes | yes |
| `/mobile-release:ship-release` | The production path — audit, build, sign, upload, submit for review, staged or phased rollout. Refuses to proceed on a BLOCK, and stops for explicit approval before every irreversible step. | yes | yes |

There is also one executable, `bin/mobile-release-doctor`, which Claude Code adds to the Bash tool's
`PATH` while the plugin is enabled, so it runs as a bare command:

```bash
mobile-release-doctor                              # both platforms, current directory
mobile-release-doctor --project-dir ~/src/myapp --platform ios
```

Presence is not validity — pair it with the per-credential checks in
`skills/release-automation/references/credentials.md`.

## Skills

Twelve skills. Two entry points, four Android, four iOS, two shared.

> **Start here.** If you are beginning a mobile app rather than fixing one step of an existing release,
> read `ship-from-scratch` first. It is the only skill that says what order to do everything else in,
> and its core advice is the kind you can only act on early: get an empty app to TestFlight and Play's
> internal track *before* writing features.

<details open>
<summary><b>Entry points</b> — two skills that govern the others rather than performing a step</summary>

| Skill | What it does |
| :--- | :--- |
| `ship-from-scratch` | Sequences a greenfield iOS + Android app from an empty repo to a live release, as eight phases with an explicit "do this before you write any feature code" boundary — day-one Apple and Google account enrollment and their uncompressible lead times, choosing the bundle identifier once, signing before features, proving the pipeline by shipping a do-nothing shell to both stores, CI from the first build, the decisions that are expensive to reverse, running the review audits early instead of at submission, and staged rollout. Includes a week-one plan and a cross-platform decision table. |
| `release-automation` | The automate/human split: which release steps an agent can do unattended, which need a named credential first, and which are permanently human-only because they need a browser, a legal identity, a payment, or a Console form with no API. Also the exact secret set full automation requires, how to verify each is valid before a release run, what is irreversible and therefore a human decision, how to behave on a re-run, and what is still worth doing with no credentials at all. |

</details>

<details open>
<summary><b>Android</b></summary>

| Skill | What it does |
| :--- | :--- |
| `android-cli` | Drives Google's `android` CLI (1.0) — environment setup, JSON artifact discovery via `android describe`, SDK packages, emulators, `run`, `layout`/`screen` inspection, Knowledge Base lookup, plus a full fallback map to `sdkmanager`/`avdmanager`/`adb`. |
| `android-build-sign` | Source tree to a signed, verified AAB or APK — Gradle variant discovery, `versionCode`/`versionName`, `keytool` upload keystores, `signingConfigs`, Play App Signing, R8 mapping and native symbols, `bundletool`/`apksigner` verification, target-API floor. |
| `play-store-publish` | Uploads a signed AAB and moves it across tracks — service-account auth, `fastlane supply`, the raw Publishing API v3 edit lifecycle, staged rollout with `userFraction`, mapping and symbol upload, CI. |
| `play-store-listing` | Pre-submission audit of the Play listing and its policy declarations — asset specs, metadata limits, Data safety, IARC rating, ads and target-audience declarations, restricted-permission forms, the 12-testers/14-days rule. |

</details>

<details open>
<summary><b>iOS</b> — requires macOS with Xcode</summary>

| Skill | What it does |
| :--- | :--- |
| `ios-build-sign` | Source tree to a signed, verified `.ipa` — project discovery, versioning, certificates and provisioning profiles, App Store Connect API keys, CI keychain setup, `fastlane match`, `xcodebuild archive` / `-exportArchive` with a complete `ExportOptions.plist`, `codesign` verification. |
| `app-store-publish` | `.ipa` to TestFlight and to the store — `xcrun altool --upload-app`, Transporter, `fastlane pilot`/`deliver` with a complete Fastfile, internal vs external groups and Beta App Review, review submission and phased release, the ITMS upload errors. |
| `app-store-review` | Pre-submission sweep of a real project against App Review — purpose strings, privacy manifest and required-reason API codes, third-party SDK signatures, ATT, account deletion, debug leftovers — then assets, metadata limits, and what to write in App Review notes. |
| `apple-docs` | Reads Apple's developer documentation from the terminal — the `/tutorials/data/…json` DocC endpoints behind the JavaScript-only doc pages, the per-framework symbol index that stands in for Apple's dead search API, `jq` recipes for a symbol's signature and OS availability, the HIG JSON route, WWDC transcripts, and `xcrun docc` for local packages. The iOS counterpart to `android-cli`'s `docs` commands. |

</details>

<details open>
<summary><b>Store assets</b> — both stores</summary>

| Skill | What it does |
| :--- | :--- |
| `store-screenshots` | Screenshots at the exact pixel dimensions each store accepts, reproducibly — device slot selection, simulator and emulator capture with clean status bars, `fastlane snapshot`/`screengrab`, Maestro flows, determinism controls, ffmpeg resize without distortion. |
| `store-preview-videos` | App Store app previews and Play promo videos — the file-vs-YouTube-URL asymmetry, `simctl io recordVideo` and `adb shell screenrecord`, Apple's duration/resolution/codec/audio constraints and poster frame, ffmpeg recipes, delivery via `fastlane deliver`. |

</details>

## Companion skills

The marketplace also lists **fourteen third-party plugins** covering ground `mobile-release`
deliberately does not — the `asc` CLI, simulator automation, ASO copy, Swift concurrency and testing,
accessibility audits, and a curated set of release-adjacent iOS framework skills.

**Nothing is vendored.** Each is fetched from its author's own repository at install time and stays
under its author's copyright and license. Thirteen of the fourteen are MIT; one —
`swift-ios-release-skills` — is PolyForm Perimeter 1.0.0, which is source-available rather than open
source and carries a noncompete clause. It is labelled as such everywhere it appears.

See **[docs/companion-skills.md](docs/companion-skills.md)** for what each one does, why it is listed,
its license, and the install command. Listing is not endorsement — read a third-party skill before you
enable it.

## Requirements

Nothing here installs a toolchain for you.

### Android

- A JDK (17+ for current AGP) and the Android SDK.
- Google's `android` CLI 1.0 is strongly recommended — `android-cli` covers installing it per platform,
  and documents the `sdkmanager`/`avdmanager`/`adb` fallback if you cannot.
- For signing and upload: a release keystore, and a Google Play service account JSON with the right
  Play Console permissions.

### iOS

- **macOS with Xcode.** Not optional, and there is no workaround — `xcodebuild`, `xcrun`, and `simctl`
  do not exist on Linux or Windows, and no skill here can fake them. The skills say so and stop rather
  than producing something that looks like a build.
- An Apple Developer Program membership, and an App Store Connect API key (`AuthKey_*.p8`) for anything
  automated.

### Both

- [fastlane](https://fastlane.tools) is optional but recommended. The skills describe the raw API and
  CLI paths **first** so you can work without it, and note the fastlane equivalent where one exists —
  `match`, `gym`, `pilot`, `deliver`, `supply`.

## How it behaves

The rules these skills follow, because each one is a mistake that costs a rejection or a leaked key:

- **Never upscale a capture to reach a target size.** Change the device, not the pixels. A padded or
  stretched screenshot is a rejected screenshot set.
- **Never claim a build succeeded without a signing authority.** A `codesign` output with no
  `Apple Distribution` line is a failure, however clean the log looked.
- **Presence is not validity.** A key that exists can still be revoked, wrong-scoped, or un-invited.
  Every credential has a verification command, separate from the check that it is there.
- **Stop before anything irreversible.** A production rollout percentage, a review submission, an
  external TestFlight group — those are human decisions and the skills ask, every time, even on a
  re-run.
- **Say what was *not* done.** Every output has a section for it. An upload that did not happen is
  stated, not omitted.
- **Never print a credential.** `mobile-release-doctor` reports presence and CI secret *names* only.
- **Nothing is smoothed over.** A number that could not be confirmed says so, and says how to get
  ground truth — see below.

## On accuracy

Store rules change, and they change without much warning. Screenshot dimensions get added and retired,
privacy requirements gain enforcement deadlines, API endpoints get deprecated, and review guidelines
get renumbered.

Every skill states the date its contents were researched and cites the first-party source behind each
non-obvious claim. Individual claims are marked in place:

| Mark | Means |
| :--- | :--- |
| `[verified]` | Read off a primary vendor source on the research date. |
| `[snippet]` | Seen only in a secondary source or search-result excerpt. Plausible, unconfirmed. |
| `[unverified]` | Not confirmed anywhere. Run the check given before relying on it. |

Treat a skill older than a few months as a strong prior rather than as current fact, and check the
official source before a submission you care about. **A stale `[verified]` line is the most valuable
bug report this repo can receive** — see [Contributing](#contributing).

## A note on credentials

These skills tell you to create keystores, `.p8` keys, provisioning profiles, and service account
JSON. None of that belongs in a git repo. This repo's `.gitignore` blocks the usual filenames as a
backstop, but that only protects *this* repo — set the same rules up in yours, and keep secrets in a
secret manager or your CI provider's encrypted variables.

## Contributing

A store rule that changed, a command that no longer behaves as described, a `[verified]` claim that is
now stale, or an attribution error on the companion list — all of these are bugs, and the first is the
most valuable report this repo receives. There are
[three issue templates](https://github.com/Art-of-Technology/claude-mobile-skills/issues/new/choose)
for exactly those cases; a stale-claim report asks for the first-party URL and the date you read it,
because that is what lets the correction be marked `[verified]`.

See [CONTRIBUTING.md](CONTRIBUTING.md) for the confidence-mark rules, the skill-authoring conventions,
and the three checks to run before opening a PR. Release history is in
[CHANGELOG.md](CHANGELOG.md).

## Security

No application, no service, no dependency — markdown plus one `sh` script. The surface that does matter
is the credential handling these skills instruct: guidance that would lead someone to leak an upload
keystore, a `.p8`, or a service-account JSON is a security bug here. See [SECURITY.md](SECURITY.md), and
never put a real credential in a report.

## License

MIT — see [LICENSE](LICENSE). The companion skills listed in
[docs/companion-skills.md](docs/companion-skills.md) are **not** covered by it; each stays under its own
author's license.
