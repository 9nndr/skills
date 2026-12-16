---
name: preflight
description: Run the App Store and Play submission audits against the real project and report BLOCK, RISK, or CLEAR per section, with the exact fix and file/line for every finding. Uploads nothing, submits nothing, and changes nothing on disk unless asked to apply a fix.
when_to_use: Use for "is this ready to submit", "will Apple reject this", "audit the listing", "check before we ship", "we got rejected — what did we miss", "run the pre-submission checks", or immediately before /mobile-release:ship-release.
argument-hint: "[ios|android|both] [--fix]"
arguments: platform mode
allowed-tools: Read Grep Glob
---

Decide whether pressing Submit is safe, and say exactly what to change if it is not. Run every section
against the **real project** using the commands the audit skills give, not by reading code and guessing.

Platform: `$platform` if given, otherwise audit every platform present in the repo.
Mode: if `$mode` is `--fix`, apply the repo-level fixes after reporting and list each change. Default is
report-only.

## Preconditions

- A project on disk. That is all. **No credentials required** — this is the highest-value command in a
  session with no store access.
- If the project has never been built, say so: some checks read build outputs (the merged manifest,
  artifact size) and will be marked NOT CHECKED rather than passed.

## What it changes on disk

Nothing, by default. With `--fix`, only repo-level fixes — `Info.plist` keys,
`PrivacyInfo.xcprivacy`, manifest permission replacements, `targetSdk`, metadata text files. Never a
Console form, never an upload, never a version bump.

## Steps

### 1. Audit iOS — `app-store-review`

Run every section; do not ask which. The executable sweep first, because it produces evidence rather
than opinion:

- Purpose strings declared, versus permission-gated frameworks the code actually touches. **A framework
  with no matching key is a BLOCK** — the app terminates the first time a user hits that permission.
- `PrivacyInfo.xcprivacy` present, and its required-reason categories complete. Only the 17 approved
  codes; if none fits, the answer is Apple's new-reason request form, not an invented code. Since
  **2024-05-01** an app that does not describe its required-reason API use is not accepted.
- Third-party SDKs that must ship their own manifest **and signature**. Any Flutter, Firebase,
  Facebook, or React Native app is almost certainly on Apple's list.
- Placeholder text, staging URLs, `#if DEBUG` leakage a reviewer could reach — guideline 2.1.
- `TARGETED_DEVICE_FAMILY` — `1,2` on an iPhone-only product declares iPad, which makes 13" iPad
  screenshots required and invites an iPad-layout rejection.
- Account deletion where account creation exists — 5.1.1(v).
- Icon alpha channel.
- Assets and metadata against the current slot table and character limits. **App Review Notes are 4000
  bytes, not characters** — multi-byte characters truncate it earlier than it looks.
- Guideline exposure: 2.1, 2.3, 3.1.1, 4.2, 5.1.1, plus 4.7 for mini apps or emulators and 2.2 if beta
  language survived into the release build.
- The App Review notes themselves, including the paragraph that pre-empts a feature which *looks* like a
  violation. That paragraph is the highest-value thing in the field.

### 2. Audit Android — `play-store-listing`

Every section, PASS / WARN / FAIL:

- Signed `.aab`, `versionCode` higher than every code ever uploaded, `targetSdk` at the Play floor,
  `minifyEnabled` on with `mapping.txt` retained, no `debuggable`, no cleartext, no hardcoded secrets,
  under the 4 GB install cap.
- Listing completeness per locale — a partially translated listing looks broken, not multilingual. No
  placeholder text. No ranking claims in the title.
- App content declarations. **These cannot be verified from the repo** — mark them NOT CHECKABLE and
  hand over the answer sheet rather than guessing at their state.
- Restricted permissions against the **merged** manifest, not the source manifest. SDKs inject
  permissions nobody wrote:

  ```bash
  ./gradlew :app:processReleaseManifest
  grep 'uses-permission' app/build/intermediates/merged_manifests/release/AndroidManifest.xml
  ```

  For every restricted permission, propose the **narrower API first**. Each replacement turns a
  weeks-long human review into a manifest edit — that is the biggest schedule win in this command.
- Launch timeline exposure: new personal account, pre-launch report state, managed publishing, demo
  account.

### 3. The declaration-versus-behaviour diff

The check that catches the top rejection cause on both stores, and the one nobody does by hand. Three
columns that must agree, and reviewers diff them:

1. The privacy policy text.
2. The declared answers (Play Data safety / Apple App Privacy).
3. What the app actually does — merged-manifest permissions, bundled SDKs, runtime prompts.

```bash
./gradlew :app:dependencies --configuration releaseRuntimeClasspath > deps.txt
grep -Ei 'firebase|crashlytics|analytics|admob|play-services-ads|facebook|appsflyer|adjust|amplitude|mixpanel|segment|sentry|braze|onesignal|branch' deps.txt
```

Every row without a match in all three places is a finding. Write the completed answer sheet to disk so
a person types rather than decides.

Also prove the privacy policy URL is live:

```bash
curl -sSI https://example.com/privacy | head -n 1     # expect 200, not a redirect to a login page
```

### 4. Assets

Cross-check what exists against what the declared device families require. Missing required screenshot
slots are a submission blocker, and `store-screenshots` regenerates them — `/mobile-release:screenshots`.

### 5. Freshness

Both audit skills carry per-row confidence marks, and several Play numbers could not be verified from a
primary source at their research time. **Do not present a `[snippet]` number as authoritative.** Where a
finding rests on an unverified spec, say so and name the fastest ground truth: the Console upload form,
which rejects a wrong-sized asset immediately.

## Where it stops

- At a verdict. It never uploads, never submits, never touches a track or a Console.
- With `--fix`, at repo-level changes only — and it lists every one.
- It does not decide to ship. A CLEAR verdict is an input to `/mobile-release:ship-release`, not
  permission.

## Output

One verdict table per store, then BLOCK items with the exact fix and file/line, then RISKs, then what to
write in the Notes. **A single BLOCK means do not submit.**

```
### Submission readiness — Notes 2.7.0 (143)              2026-08-06

App Store
| # | Area | Verdict | Finding |
|---|---|---|---|
| 1 | Executable checks | **BLOCK** | AVCaptureDevice linked, no NSCameraUsageDescription |
| 2 | Assets and metadata | RISK | iPad declared, no 13" screenshots uploaded |
| 3 | Privacy declarations | **BLOCK** | PrivacyInfo.xcprivacy missing …CategoryUserDefaults |
| 4 | Guideline exposure | RISK | Account creation exists, no in-app deletion (5.1.1(v)) |
| 5 | Review notes | **BLOCK** | No demo account; the app opens on a login wall |

Play
| # | Check | Status | Notes |
|---|---|---|---|
| 1 | Build gates | **FAIL** | targetSdk 35; API 36 required from 2026-08-31 |
| 2 | Restricted permissions | **FAIL** | QUERY_ALL_PACKAGES, no eligible category |
| 3 | App content | NOT CHECKABLE | Console-only — answer sheet written to release-notes/ |

VERDICT: DO NOT SUBMIT — 3 BLOCK, 2 FAIL.
Of those, 4 are repo changes I can make now (--fix). 1 is yours: the demo account.
```

Cite the file and line for every finding. State plainly what was not checked and why.
