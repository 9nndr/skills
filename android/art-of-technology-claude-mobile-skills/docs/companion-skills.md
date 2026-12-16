# Companion skills

`mobile-release` covers Android and iOS **build, signing, store publishing, and store assets**. It
deliberately stops there. A lot of the work around a release — writing the tests that gate it,
auditing the code you are about to ship, driving App Store Connect, checking accessibility before
Apple does — is already covered by excellent skills written by other people in the Swift community.

Rather than copy their work, this marketplace **lists them alongside `mobile-release`** so you can
install any of them with one command. **We do not host, vendor, fork, or modify any of this code.**
Every listed plugin is fetched directly from its author's own repository at install time, and each
remains under its author's copyright and license.

Most of these were found via Paul Hudson's index,
[twostraws/swift-agent-skills](https://github.com/twostraws/swift-agent-skills) — a curated list of
open-source agent skills for Swift and Apple platform development. If you write Swift, read the whole
index; it covers plenty of ground (SwiftData, App Intents, Widgets, architecture, Core Data, focus
management) that is out of scope for a release-focused plugin.

---

## ⚠️ Listing is not endorsement

We have read enough of each repo to describe it accurately and to record its license. We have **not**
audited any of it, and we do not control it — an upstream change lands in your environment the next
time you install or update. Borrowing the index's own words:

> **Before you install a third-party agent skill, please make sure you have read it thoroughly and
> that you trust the author.** Being listed here is *not* an endorsement; you need to exercise your
> own judgement.

That applies to this page too. Read the skill before you enable it.

**Licenses differ, and one of them is not open source.** Every entry records its license, and all but
one are MIT. [`swift-ios-release-skills`](#broader-ios-coverage) is **PolyForm Perimeter 1.0.0** —
source-available, with a clause forbidding you to use it in a product that competes with it. If you
only develop apps, that clause will not reach you; if you publish your own agent-skill collection,
read the license first. It is also the reason we list that one rather than borrowing from it.

---

## Install

Add this marketplace once:

```
/plugin marketplace add Art-of-Technology/claude-mobile-skills
```

Then install whichever you want:

```
/plugin install asc@art-of-technology
```

Everything below is optional and independent — `mobile-release` works without any of it.

---

## Shipping to the App Store

### `asc` — App Store Connect CLI Skills
**[rudrankriyam/app-store-connect-cli-skills](https://github.com/rudrankriyam/app-store-connect-cli-skills)**
· Rudrank Riyam · MIT

The largest overlap with what we do, and the one we recommend first. 22 skills built around the
unofficial [`asc` CLI](https://github.com/rorkai/App-Store-Connect-CLI): `asc-xcode-build`,
`asc-signing-setup`, `asc-testflight-orchestration`, `asc-build-lifecycle`, `asc-release-flow`,
`asc-metadata-sync`, `asc-localize-metadata`, `asc-shots-pipeline`, `asc-aso-audit`,
`asc-whats-new-writer`, `asc-submission-health`, `asc-notarization`, `asc-crash-triage`,
`asc-wall-submit`, and more.

It uses `asc` where `mobile-release` uses fastlane, so the two **complement** each other rather than
conflict — pick whichever toolchain your project already has. Community-maintained and not affiliated
with Apple.

```
/plugin install asc@art-of-technology
```

### `appstore-review` — App Store Review Readiness
**[3paws-ai/mobile-ai-skills](https://github.com/3paws-ai/mobile-ai-skills)** · Dann Beauregard
([@dannbeau](https://github.com/dannbeau)) / 3 Paws AI Studio · MIT

A pre-submission audit against the App Store Review Guidelines: app completeness (Guideline 2.1),
privacy manifest (ITMS-91053 / ITMS-91061), IAP and subscription compliance, ATS, export compliance,
entitlements, plus a full submission-metadata checklist. Ordered by real-world rejection frequency.
Run this before you upload the build our skills produced.

```
/plugin install appstore-review@art-of-technology
```

### `app-store-aso` — App Store ASO Optimization
**[timbroddin/app-store-aso-skill](https://github.com/timbroddin/app-store-aso-skill)** · Tim Broddin · MIT

Title, subtitle, keyword field, and description copy. Pairs with our store-listing skills.

```
/plugin install app-store-aso@art-of-technology
```

### `dimillian-release-skills` — App Store Changelog + performance/concurrency review
**[Dimillian/Skills](https://github.com/Dimillian/Skills)** · Thomas Ricouard · MIT

We list three skills from Thomas's collection: `app-store-changelog` (release notes from commit
history), `swiftui-performance-audit`, and `swift-concurrency-expert`. His repo contains
[several more](https://github.com/Dimillian/Skills) that are worth a look but sit outside a release
workflow.

```
/plugin install dimillian-release-skills@art-of-technology
```

---

## Build and simulator tooling

### `ios-simulator-skill` — iOS Simulator & Xcode Build
**[conorluddy/ios-simulator-skill](https://github.com/conorluddy/ios-simulator-skill)** · Conor Luddy · MIT

29 scripts over `xcodebuild`, `xcrun simctl`, and `idb`. Notable for token-efficient build output —
a build returns one summary line and you drill into errors on demand — and for accessibility-driven
simulator navigation (find by meaning, not by pixel coordinates). Directly useful for automated
screenshot capture. Requires macOS 12+, Xcode CLT, and Python 3.

```
/plugin install ios-simulator-skill@art-of-technology
```

---

## Pre-release quality gates

### `ios-code-audit`
**[jazzychad/ios-code-audit](https://github.com/jazzychad/ios-code-audit)** · Chad Etzel · MIT

Whole-codebase audit pass. A reasonable gate before cutting a release build.

### `swift-testing-pro`
**[twostraws/Swift-Testing-Agent-Skill](https://github.com/twostraws/Swift-Testing-Agent-Skill)** · Paul Hudson · MIT

Writes, reviews, and improves Swift Testing code with modern APIs. The index also lists Swift Testing
skills by [Eduardo Bocato](https://github.com/bocato/swift-testing-agent-skill) and
[Antoine van der Lee](https://github.com/AvdLee/Swift-Testing-Agent-Skill) — both MIT, both good,
both installable directly from their own repos.

### `swift-concurrency`
**[AvdLee/Swift-Concurrency-Agent-Skill](https://github.com/AvdLee/Swift-Concurrency-Agent-Skill)** · Antoine van der Lee · MIT

async/await, actors, `Sendable`, data-race prevention, Swift 6 migration. Strict concurrency is one of
the most common reasons a release build stops compiling, which is why it earns a place here.

### `swiftui-pro`
**[twostraws/SwiftUI-Agent-Skill](https://github.com/twostraws/SwiftUI-Agent-Skill)** · Paul Hudson · MIT

SwiftUI code review for modern-API usage, maintainability, and performance.

### `swift-security-expert`
**[ivan-magda/swift-security-skill](https://github.com/ivan-magda/swift-security-skill)** · Ivan Magda · MIT

Keychain Services, biometric auth, CryptoKit, credential lifecycle, certificate trust, OWASP mapping.
Relevant when you are filling in App Store privacy and export-compliance answers.

---

## Accessibility

Apple's **Accessibility Nutrition Labels** are part of your store listing, so accessibility is a
shipping concern, not just a quality one. Three options, all MIT:

### `swift-accessibility-skill`
**[PasqualeVittoriosi/swift-accessibility-skill](https://github.com/PasqualeVittoriosi/swift-accessibility-skill)** · Pasquale Vittoriosi

SwiftUI, UIKit, and AppKit guidance covering all nine Accessibility Nutrition Label categories.
The most directly listing-relevant of the three.

### `apple-accessibility-skills`
**[rgmez/apple-accessibility-skills](https://github.com/rgmez/apple-accessibility-skills)** · Roberto Gómez Muñoz

Three separate auditors — SwiftUI, UIKit, AppKit — producing patch-ready findings.

### `ios-accessibility`
**[dadederk/iOS-Accessibility-Agent-Skill](https://github.com/dadederk/iOS-Accessibility-Agent-Skill)** · Daniel Devesa

iOS accessibility review and implementation guidance.

---

## Broader iOS coverage

### `swift-ios-release-skills` — curated from an 86-skill iOS collection
**[dpearson2699/swift-ios-skills](https://github.com/dpearson2699/swift-ios-skills)** · Derek Pearson ·
**PolyForm Perimeter 1.0.0 — source-available, not open source**

The widest single collection in the ecosystem: 86 skills targeting iOS 26+ and Swift 6.3, covering
SwiftUI, concurrency, SwiftData, and roughly every Apple framework with a name ending in `Kit`. It has
no overlap with what `mobile-release` does — it is development, we are release — which makes it the
natural other half rather than an alternative.

We list **seven** of the 86, on one rule: release-adjacent, and not already covered by something else
on this page.

| Skill | Why it earns a place in a release workflow |
| :--- | :--- |
| `storekit` | StoreKit 2 purchases and subscriptions. Guideline 3.1.1 is a top-three rejection cause, and our `app-store-review` audits the declarations without teaching the implementation. |
| `ios-localization` | String Catalogs and `FormatStyle`. A localized store listing needs a localized app, and `deliver`/`supply` want per-locale metadata. |
| `app-clips` | An App Clip is a separate store record with its own size ceiling and review path. |
| `device-integrity` | DeviceCheck and App Attest — what you attest to in the privacy and anti-fraud answers. |
| `metrickit` | Hang, crash, and power diagnostics after the rollout starts. Decides whether to halt a staged rollout. |
| `debugging-instruments` | Crash symbolication — the other end of the mapping files and dSYMs our publish skills upload. |
| `ios-simulator` | `simctl` reference: status-bar overrides, permissions, deep links, screenshots. Feeds `store-screenshots`. |

```
/plugin install swift-ios-release-skills@art-of-technology
```

**Before you install:**

- **The license is the unusual part.** PolyForm Perimeter permits use for any purpose, redistribution,
  and modification, but forbids "providing to others any product that competes with the software," and
  requires its `Required Notice:` line to travel with any copy. Fine for building apps. Read it
  properly if you ship agent skills yourself.
- **No name collisions with the seven we list** — checked against our own 12 skills and every other
  plugin on this page. `ios-simulator` here and `ios-simulator-skill`
  ([Conor Luddy](#build-and-simulator-tooling)) are different skills with different names and can be
  installed together; the former is a `simctl` reference, the latter is 29 scripts with
  token-efficient build output.
- **The other 79 do collide, deliberately left off.** Upstream also ships `app-store-review` (same name
  as ours), plus `app-store-optimization`, `swift-testing`, `swift-concurrency`, `swiftui-performance`,
  `swift-security`, and `ios-accessibility` — each duplicating a skill of ours or an MIT entry already
  on this page. Enabling two skills with the same name and overlapping trigger descriptions makes which
  one fires unpredictable, so pick one side per domain rather than both.
- **For the full 86, go to the source.** Upstream publishes its own marketplace and eleven themed
  bundles. Nothing on this page needs to be involved:

  ```
  /plugin marketplace add dpearson2699/swift-ios-skills
  /plugin install all-ios-skills@swift-ios-skills
  ```

---

## What is deliberately not listed

- **Anything without a license.** [`daetojemax/figma-to-swiftui-skill`](https://github.com/daetojemax/figma-to-swiftui-skill)
  appears in the upstream index but has no `LICENSE` file and no license in its GitHub sidebar, so
  default copyright applies and redistribution terms are unclear. Install it from the author directly
  if you want it.
- **Skills unrelated to shipping.** SwiftData, App Intents, Widgets, Core Data, architecture patterns,
  focus management, `FormatStyle`, API design guidelines, and Figma conversion are all covered in the
  [upstream index](https://github.com/twostraws/swift-agent-skills) and are better installed from
  there. Most of them also exist in
  [dpearson2699/swift-ios-skills](https://github.com/dpearson2699/swift-ios-skills), which is one
  install rather than nine — see [Broader iOS coverage](#broader-ios-coverage) for the license caveat.
  Either way, install them from their author, not from us.

## Gaps nobody covers yet

Nothing in the Swift skills ecosystem currently covers **Android**, **Google Play / Play Console**,
**fastlane**, **Gradle and keystore signing**, **app icon generation**, or **store preview video**.
That is the ground `mobile-release` is here to hold.

## Corrections

Author of a listed skill and want the entry changed or removed? Open an issue on
[Art-of-Technology/claude-mobile-skills](https://github.com/Art-of-Technology/claude-mobile-skills)
and we will fix it. Attribution errors are treated as bugs.
