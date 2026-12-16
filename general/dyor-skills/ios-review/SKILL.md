---
name: ios-review
description: Conducts a rigorous iOS and Kotlin Multiplatform (KMP) Apple-target code and App Store release review. Audits main-thread watchdog safety, Kotlin/Native and Objective-C interop (uncaught NSException, unsynchronized mutable collections, CoreFoundation/CVPixelBuffer leaks), AVFoundation/CoreLocation/UIKitView lifecycles, Info.plist usage descriptions, PrivacyInfo.xcprivacy declarations, App Store Review Guidelines compliance, and Simulator build/launch verification. Sibling to android-review.
version: 1.0.0
author: dyor
---

# iOS & KMP Apple-Target Review (`ios-review`)

Conducts a principal-level iOS and Kotlin Multiplatform (KMP) Apple-target code and App Store release review, designed as the iOS sibling to `android-review` under the shared `Evidence + Fixes` (`>= 80` confidence) Change Review contract.

Use this skill whenever reviewing `iosMain`, `iosApp`, Swift/Objective-C interop, Xcode project configuration, `Info.plist` / `PrivacyInfo.xcprivacy`, or preparing an App Store / TestFlight release.

---

## Phase 0: Scope & Artifact Discovery

1. **Identify Apple-Target Surface:**
   - KMP Apple sources (`shared/src/iosMain/**`, `shared/src/appleMain/**`, `shared/src/commonMain/**` platform seams).
   - Native Xcode wrapper (`iosApp/**`, `Info.plist`, `*.entitlements`, `PrivacyInfo.xcprivacy`, `project.pbxproj`).
   - Store assets & metadata (`distribution/ios/**`, Fastlane metadata, release notes).
2. **Check Installed Companion Skills:**
   - Load `xcode-project-setup`, `implement-native-firebase-kmp`, `adapty-store-payments`, and `app-store-assets` when the diff touches those domains.

---

## Phase 1: 5-Pillar Deep iOS & KMP Audit

Scrutinize full files (not isolated diff hunks) against these failure modes:

### 1. Main-Thread Watchdog (`0x8badf00d`) & UI Responsiveness
- **Blocking Main Queue:** Synchronous disk I/O, large JSON decode, SHA-256 hashing of multi-MB video files, `AVURLAsset` track loading, or `AVAssetImageGenerator.copyCGImageAtTime` executed on `Dispatchers.Main` / `dispatch_get_main_queue()`.
- **Launch Time:** Heavy synchronous work in `AppDelegate` / `SceneDelegate` / root Compose initialization that risks exceeding iOS launch watchdog limits.

### 2. Kotlin/Native & Objective-C / Swift Interop Hazards
- **Uncaught `NSException`s (CRITICAL):** Kotlin `runCatching` and `try/catch (Throwable)` do **NOT** catch Objective-C `NSException`s—they abort the process immediately. Audit all calls into `AVAudioEngine` (e.g., `removeTapOnBus`, `installTapOnBus`, `startAndReturnError`), `AVCaptureSession`, `AVAssetExportSession`, `AVPlayerItem` KVO observers, `NSFileManager`, and CoreGraphics/CoreAnimation for preconditions that throw `NSException`.
- **Cross-Thread Mutable State:** Unsynchronized `mutableListOf` / `mutableMapOf` / `mutableSetOf` accessed from both Kotlin coroutines and GCD/AVFoundation callbacks (`dispatch_queue_t`).
- **Native Memory & Resource Leaks:** Unreleased `CVPixelBuffer` / `CGImage` / `CMSampleBuffer` / `CFTypeRef` handles, `memScoped` pointer escape, retain cycles in `NSNotificationCenter` or `AVPlayer` time observers (`addPeriodicTimeObserverForInterval` without matching `removeTimeObserver`).

### 3. iOS Hardware, Audio, Camera & UIKit Interop Lifecycles
- **`AVAudioSession` Contention:** Switching between camera video recording (with audio), speech recognition (`SFSpeechRecognizer`), tone playback, and video playback without cleanly deactivating/reconfiguring `AVAudioSession` categories and options (`mixWithOthers`, `allowBluetooth`, `defaultToSpeaker`).
- **`UIKitView` & `AVPlayerLayer` Cleanup:** Ensure Compose `UIKitView` / `DisposableEffect` releases `AVPlayer`, `AVCaptureSession`, Metal/MapCompose tile threads, and `CLLocationManager` delegates on disposal.
- **Background Location & Energy:** If `UIBackgroundModes` includes `location`, verify tracking starts only on explicit user action, stops reliably when the session/round ends, and matches the user-facing disclosure.

### 4. App Store Review Guidelines & Privacy Pre-Flight
- **`Info.plist` Permission Strings:** Every linked framework/API that touches Camera, Mic, Speech Recognition, Photo Library, Location, or Motion must have a specific, truthful `NS*UsageDescription` (Apple rejects generic placeholders like `"Needs camera"`). No unused permission keys that imply capabilities the app does not explain.
- **`PrivacyInfo.xcprivacy`:** Verify required-reason APIs (`NSPrivacyAccessedAPICategoryUserDefaults`, `FileTimestamp`, `SystemBootTime`, `DiskSpace`) and tracking flags (`NSPrivacyTracking`) match actual SDK + app usage.
- **Encryption Declaration:** `ITSAppUsesNonExemptEncryption` set accurately (typically `false` for standard HTTPS/TLS only) so TestFlight/App Store submissions don't stall on export compliance.
- **Guideline 5.1.1(v) Account Deletion & 4.8 Sign in with Apple:** If social login (Google) is offered, Sign in with Apple must remain present and functional; in-app account deletion must remain reachable and functional.
- **Guideline 3.1.1 IAP & Platform Copy Hygiene:** Digital unlocks/credits must use Apple IAP (StoreKit/Adapty) with no external checkout links; release notes and iOS UI must never name `"Google Play"`, `"Android"`, `"Pixel"`, or `"TestFlight"`.

### 5. Build, Signing & Simulator Runtime Verification
- Run `:shared:compileKotlinIosSimulatorArm64` to verify Kotlin/Native compilation with zero errors.
- When `xcodebuild` and an iOS Simulator are available, build the `iosApp` Debug Simulator target, boot a simulator, install and launch the `.app`, verify zero launch crash (`xcrun simctl`), and capture launch screenshot(s) as evidence.

---

## Phase 2: Standardized Output (`Evidence + Fixes`, `>= 80` Confidence)

Filter out speculative style nits. Report only concrete, evidence-backed findings with confidence `>= 80`:
- **Severity:** `CRITICAL` (crash, data loss, App Store rejection, security/privacy breach) | `MAJOR` (broken flow, leak, ANR/freeze, policy risk) | `MODERATE` (edge-case degradation).
- For every finding include: **Component (`file#lines`)**, **Root Cause**, **User/Store Impact**, **Confidence (`80–100`)**, and **Concrete Fix**.
- Include an explicit **Build & Simulator Verification** table (command, simulator device/OS, launch verdict, screenshot path).
