---
name: adversarial-release-review
description: Runs a comprehensive, multi-agent adversarial release review across everything changed since the last release for Google Play and the Apple App Store. Identifies major functional blocks, runs mechanical/compiled-artifact gates (R8 AAB, play-prepublish-check, unit tests, backend deploy parity), pits two adversarial specialist agents against each other across security, privacy, store policy, and Android/iOS/KMP quality (composing android-review and ios-review), resolves agreed CRITICAL/MAJOR blockers, verifies on a constrained Play-review AVD and iOS Simulator, and produces a signed Go/No-Go release report noting all resolved issues and any remaining disagreements.
version: 1.0.0
author: dyor
---

# Skill: Adversarial Release Review (`adversarial-release-review`)

A **Stage 5 Release Review** (`--marketplaces`: Google Play + Apple App Store) protocol combining:
- The **2-agent adversarial cross-examination & consensus model** from `adversarial-improvement`,
- The **compiled-artifact, Play Vitals, and `Evidence + Fixes` (`>= 80` confidence)** discipline from `android-review` and `play-prepublish-check`, and
- The **Apple-target & App Store compliance** discipline from `ios-review`.

Designed to ship **0-defect releases** (both minor updates and first releases) with full human accountability and zero rubber-stamping.

---

## Overview of the 5 Stages

```mermaid
flowchart TD
    S0["Stage 0: Pull Latest & Map Functional Blocks (last-release..HEAD)"]
    S1["Stage 1: Mechanical & Compiled-Artifact Gates (R8 AAB, prepublish_check, Tests, Manifest/Plist/Privacy Diff)"]
    S2["Stage 2: 2-Agent Adversarial Audit & Cross-Examination (Security/Privacy/Policy vs. Android/iOS/KMP Quality)"]
    S3["Stage 3: Fix Agreed CRITICAL & MAJOR Blockers -> Re-Build & Re-Verify"]
    S4["Stage 4: Live Constrained Play-Review AVD + iOS Simulator Verification -> Signed Release Report"]

    S0 --> S1 --> S2 --> S3 --> S4
```

---

## Stage 0 — Scope, Functional Blocks & Prior Evidence (`release_scope.md`)

1. **Sync & Pin Delta:**
   - Pull latest `main` (`git pull`) and identify the exact previous release commit/tag (e.g., last `chore(release)` commit).
   - Enumerate every commit in `<last-release>..HEAD` and group the diff into **3–8 Logical Functional Blocks** (e.g., *Build/Platform Upgrades*, *Feature A*, *Backend/Web*, *Store/Content Assets*), ranking each block by **blast radius**.
2. **Declare Release Mode:**
   - **Minor Update** (regression, manifest/plist/privacy drift, R8, versionCode, backend parity) vs. **First Release** (initial store declarations, SHA-1 keys, IAP review screenshots, privacy policy launch).
3. **Harvest Prior Visual Evidence:**
   - When pre-change UI is no longer runnable in the current build, collect existing `.adversarial_reviews/*/walkthrough.md` reports and screenshots as supplementary visual UX evidence—explicitly noting which blocks have prior visual proof and which need fresh runtime verification.

---

## Stage 1 — Mechanical & Compiled-Artifact Gates

Run all deterministic checks **before** or in parallel with agent code review so critics argue from compiled facts, not guesses:

1. **Unit & Backend Test Suites:** Run KMP host unit tests (`:shared:testAndroidHostTest` / `:shared:testDebugUnitTest`), Node backend tests (`node --test functions/*.test.js`), and iOS Kotlin compilation (`:shared:compileKotlinIosSimulatorArm64`).
2. **R8 Release AAB & `play-prepublish-check`:**
   - Build `:androidApp:bundleRelease` (or verify release config + `missing_rules.txt`).
   - Run `play-prepublish-check`'s `scripts/prepublish_check.sh` against the built AAB to inspect the **merged** `AndroidManifest.xml` (catching transitive `AD_ID`, `READ_MEDIA_*`, `debuggable`, cleartext, backup, exported components, tracked secrets, signing, and AAB size delta).
3. **Apple Manifest & Privacy Diff:**
   - Inspect `Info.plist`, `*.entitlements`, `PrivacyInfo.xcprivacy`, and `iosApp` Xcode changes since `<last-release>`.
4. **Security, Privacy & Backend Parity Checks:**
   - Check `SPECS/security-audit-report.md` (if present) for any open pre-launch / release blockers.
   - Check `SPECS/privacy-values.md` and `functions/research-copy.js` for any drift against the published privacy policy.
   - Verify whether any changed `functions/` endpoints or web assets require Firebase deployment before the mobile release ships.

---

## Stage 2 — Two-Agent Adversarial Audit & Cross-Examination

Spawn **two independent, read-only adversarial review agents** (via `invoke_subagent` in parallel) with distinct mandates so they actively challenge each other's blind spots:

### Agent A — Security, Privacy, Backend & Dual-Store Policy Adversary
- **Mandate:** Assume hostile attackers and strict Google Play + Apple App Store reviewers.
- **Audit Scope:** Every Functional Block in `<last-release>..HEAD` + `functions/` + merged `AndroidManifest.xml` + `Info.plist` / `PrivacyInfo.xcprivacy` + `SPECS/security-audit-report.md` + `SPECS/privacy-values.md`.
- **Checks:**
  - Auth, authorization, IDOR, injection, rate limits, secret exposure, and PII/GPS leakage in new or modified endpoints (e.g., GPS course detection must never leak raw coordinates to public swing docs).
  - Google Play Policy: permissions vs. declarations (`AD_ID`, location prominent disclosure, camera/mic/activity), Photo Picker compliance, Data Safety accuracy, store-neutral release notes (≤ 500 chars).
  - Apple App Store Guidelines: `Info.plist` usage descriptions, `PrivacyInfo.xcprivacy`, `ITSAppUsesNonExemptEncryption`, Guideline 5.1.1(v) deletion, 4.8 Sign in with Apple, 3.1.1 IAP compliance, no Android/Play brand leaks.

### Agent B — Principal Mobile Quality, Stability & KMP Runtime Adversary (`android-review` + `ios-review`)
- **Mandate:** Assume a 2 GB RAM Android device running an R8-minified release build AND a strict iOS device running Kotlin/Native.
- **Audit Scope:** Every Functional Block in `<last-release>..HEAD`, applying full `android-review` + `ios-review` checklists.
- **Checks:**
  - Build/platform upgrades (AGP, Kotlin, Compose, MapCompose, Gradle): R8 keep-rule regressions, serialization breakage, library lifecycle changes.
  - Main-thread safety / ANRs / iOS watchdog (`0x8badf00d`), coroutine structured concurrency & `CancellationException` handling, unsynchronized mutable state across threads.
  - Kotlin/Native `NSException` crash risks, `AVAudioSession` / CameraX / Media3 / `UIKitView` / MapCompose resource leaks.
  - Play Vitals bad-behavior risks (`https://google.play/business/vitals/`): ANRs, crashes, wake locks, LMK/bitmap memory, cold-start permission prompts, broken-functionality fallbacks when on-device ML models are absent.

### Round 1 (Independent Audit) → Round 2 (Adversarial Cross-Examination & Consensus)
1. **Round 1:** Both agents inspect the functional blocks and mechanical gate outputs independently and submit structured findings with confidence `>= 80` (`CRITICAL`, `MAJOR`, `MODERATE`).
2. **Round 2 (Cross-Examination):**
   - Pass **Agent A's findings to Agent B** and **Agent B's findings to Agent A**.
   - Each agent must explicitly **AGREE**, **DISPUTE** (citing exact code/file evidence), or **ESCALATE/DOWNGRADE** every finding from the other agent.
   - Classify every finding into:
     - **Agreed `CRITICAL` / `MAJOR` Blockers** → Must fix before shipping.
     - **Agreed `MODERATE` / Post-Release Follow-ups** → Fix if trivial/safe, otherwise track cleanly.
     - **Remaining Disagreements** → Explicitly preserved in the final report with both agents' arguments and the recommended human call.

---

## Stage 3 — Remediate Agreed Blockers & Re-Verify

*(Skip only if the user explicitly requested an audit-only report.)*
1. Fix every **Agreed `CRITICAL` and `MAJOR`** blocker with minimal, surgical diffs (avoiding late-stage refactoring risk).
2. Re-run all affected unit tests, backend tests, `:androidApp:bundleRelease`, `prepublish_check.sh`, and `:shared:compileKotlinIosSimulatorArm64`.
3. Have **Agent A and Agent B sign off** on the remediation diffs (confirming zero regressions introduced).

---

## Stage 4 — Live Runtime Verification & Signed Release Report

1. **Constrained Play-Review AVD Pass (Android):**
   - Boot/use a constrained AVD (`2 GB RAM`, `256 MB` heap, `ps16k` if installed, no AICore) and install the release (or unseeded debug if release key isn't sideloadable) build.
   - Run the 4 Play-review probes (Cold Launch + `meminfo`, Heavy Payload / ANR + `gfxinfo`, Missing-Model Fallback UX, Wake-Lock / `dumpsys power`), capturing and inspecting PNG screenshots via `read_file`.
2. **iOS Simulator Build & Launch Check:**
   - Build `iosApp` for an available iOS Simulator via `xcodebuild`, install & launch via `xcrun simctl`, verify zero crash, and capture + inspect a PNG screenshot via `read_file`.
3. **Write Final Report (`.adversarial_reviews/release-<YYYY-MM-DD>/release_review.md` + artifact copy):**
   - **Executive Go / No-Go Verdict** (`SHIP`, `SHIP AFTER FIXES`, or `BLOCK`) + Release Delta summary.
   - **Functional Block Inventory & Risk Matrix** (all blocks changed since last release, plus linked `.adversarial_reviews/` UX evidence).
   - **Mechanical & Compiled-Artifact Gate Results** (`PASS` / `WARN` / `FAIL` table for R8 AAB, `prepublish_check.sh`, `Info.plist`/`PrivacyInfo.xcprivacy`, unit/backend tests, Firebase deploy parity).
   - **Runtime Verification Evidence** (Constrained Android AVD + iOS Simulator tables with embedded screenshots & `meminfo`/`gfxinfo`/`power` telemetry).
   - **Agreed Defects Found & Resolved** (table + concise root cause & fix verification for every `CRITICAL`/`MAJOR` item).
   - **Subagent Signed Verdicts** (signed sign-off callouts from Agent A and Agent B).
   - **Remaining Disagreements & Accepted Tradeoffs (MANDATORY):** Every point where Agent A and Agent B did not reach agreement, with both positions and the recommended call for the release owner.
   - **Store Submission Checklist:** Version/build numbers, store-neutral release notes (≤ 500 chars), and any backend deploy/flag steps.
