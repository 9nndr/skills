---
name: shorebird-release
description: Shipping the app — keeping every change Shorebird-patchable (Dart code and, on Flutter 3.50.2+ releases, assets such as images, JSON and existing fonts; avoid native, new-font-family and plugin changes), Shorebird store releases and over-the-air Dart patches (staging track → preview → promote to a percentage of users → raise to 100%, or roll back), release APK/AAB/IPA builds, versioning, signing, tagging and the release checklist. Use for any release or patch, before adding an asset/font/icon/native file/plugin, or to decide whether a change needs a store release.
---

# Shorebird and releases

## Part 1 — Keep changes patchable

A Shorebird patch always replaces **Dart code**. It can also replace **Flutter assets** — the
images, JSON files, fonts and shaders bundled through `pubspec.yaml` — but only for some releases.

### Step 0 — Which Flutter version was the release built with?

Check it first (`shorebird releases list`, or the `--flutter-version` the release was built with).
The patch can carry assets only if the **release** was built with Flutter 3.50.2+; the CLI version
used for the patch matters too.

| The release was built with | Assets in a patch |
|---|---|
| **Flutter older than 3.50.2** | **Never patch images or any asset.** A patch there carries Dart code only. A new or changed image, JSON, Lottie or font needs a store release (or must wait for the next one). Don't use `--allow-asset-diffs` to push it through: the patch would still leave the asset out (the flag only hides the warning), so users never get it. |
| **Flutter 3.50.2 or newer** (and Shorebird CLI 1.6.156+, on Android or iOS) | Assets can ship in a patch, within the limits under *Asset limits and checks* below (100 MB, 500 files). |

To start patching assets, make one store release built with Flutter 3.50.2+ and Shorebird CLI
1.6.156+; every later patch to that release can then carry assets. Say this up front when a
change needs a new asset and the release is older.

Pick the first option that works:

1. Pure Dart under `lib/` (widgets, ViewModels, theme, ARB text, remote-config defaults).
2. Server-driven: remote config or the backend.
3. Reuse what's bundled: Material `Icons.*` → `CupertinoIcons.*` → existing SVGs/images → existing
   fonts and animations. Draw new visuals in code (`CustomPainter`).
4. Add or replace an asset (image, JSON, Lottie, an existing font) in the patch — only when Step 0
   says the release is Flutter 3.50.2+ and the changed assets fit the limits below; otherwise it's
   a store release.
5. Otherwise — new font family or weight, launcher icon, native splash, native file, plugin with
   native code, version bump — **say up front that it needs a store release**, and again in the
   summary.

| Patchable | Needs a store release |
|---|---|
| Anything in `lib/`, ARB text, remote-config defaults | `android/`, `ios/`, Gradle, manifest, plist, permissions |
| New or replaced images, JSON, Lottie, other assets (Flutter 3.50.2+ release) | Any asset change on a release built with older Flutter |
| A Material/Cupertino icon used for the first time, an update to a font already in the release | A new font family or weight, launcher icons, native splash |
| Pure-Dart package changes | Plugins with native code, Firebase native config, version number |
| | Add-to-app modules and macOS/Windows/Linux apps (no asset patching yet) |

**Asset limits and checks** (releases built with Flutter 3.50.2+ only):

- A patch carries up to **100 MB** of changed assets in up to **500 files** (only 5 MB
  before CLI 1.6.156, so keep the CLI current everywhere, CI included).
  Every asset that differs from the *release* counts, so assets from earlier patches use up the
  same budget. Over the limit → a store release.
- Check before publishing: `shorebird patch --dry-run` lists the changed assets and their size.
  Keep patches small anyway — compress images, prefer SVG or code-drawn visuals.
- A **new** image added in a patch doesn't pick up its `2.0x` / `3.0x` variants; replacing an image
  already in the release is fine. Add every variant with the first release, or accept 1x.
- Rolling back a patch reverts its code and assets together.
- Optional `shorebird.yaml` settings (CLI 1.6.159+, needed on every machine and CI that runs
  `shorebird`): `assets.ignore` (globs to leave out), `assets.warn_size_bytes` (default 5 MiB),
  `assets.max_size_bytes` (stop before upload).

**Not confirmed in Shorebird's docs — try it once with `--dry-run` before relying on it:**

- A **newly declared asset folder** in `pubspec.yaml` (not just a new file in a folder the release
  already declared). If `--dry-run` doesn't list the new files, it needs a store release.
- Whether `--no-tree-shake-icons` is still needed on Flutter 3.50.2+. Keep it on both release and
  patch regardless, so the two builds stay identical.

## Part 2 — Shorebird commands

`shorebird init` creates `shorebird.yaml` with one app id per flavor (`flavors:`); commit it and
`pubspec.lock`.

```bash
# Store release (patchable). Same flags must be used for every patch to it.
shorebird release android --flavor <f> -t lib/main_<f>.dart \
  --flutter-version=<project flutter version> --dart-define=<KEY>=<value> --no-tree-shake-icons
shorebird release ios     --flavor <f> -t lib/main_<f>.dart  …same flags…

# Patch: staging track → preview on a phone → promote
shorebird patch android --flavor <f> -t lib/main_<f>.dart --release-version=<version> \
  --dart-define=<KEY>=<value> --no-tree-shake-icons --track staging
shorebird preview --flavor <f> --release-version <version> --track staging
shorebird patches promote  --flavor <f> --release-version <version> --patch-number <n> --rollout 10
shorebird patches rollout  --release-version <version> --patch-number <n> --percentage 50
shorebird patches rollback --flavor <f> --release-version <version> --patch-number <n>
shorebird metrics adoption --release-version <version>
shorebird releases list --flavor <f>
```

Rules:

- A patch uses exactly its release's flavor, `-t`, `--dart-define` values and
  `--no-tree-shake-icons` (keeps the full icon fonts so any icon can be used in a patch). On
  Flutter 3.50.2+ a first-use Material icon also ships in the patch as a rebuilt icon font, but
  keep the flag on both release and patch so the two stay identical.
- Build patches from the release's tagged commit plus the fix.
- Never `--allow-native-diffs` / `--allow-asset-diffs`. Asset changes no longer need them; if the
  CLI still asks for one, the change can't be carried (native file, new font family, old release)
  and is a store release — the flag would drop it silently.
- Only `shorebird release` builds receive patches; plain `flutter build` output never does.
- Users get a patch on the launch **after** it downloads.
- Security: patch signing on; one login per person with the lowest role; CI uses an organization
  service-account token stored as a secret; roll back immediately if something breaks.

### Percentage rollouts

**In plain words:** instead of giving a patch to everyone at once, give it to a small slice of
users first (say 10%). If crash reports stay quiet, raise the slice; if the patch is broken, roll it
back — and most users never saw the problem. No app code is needed: Shorebird gives each install a
fixed random spot from 0–100 per patch, and installs below the percentage get it. A device that's
in stays in when you raise it; each new patch (or a reinstall) reshuffles who goes first. The
percentage counts only devices on that track: 10% of `stable` is 10% of `stable`.

**Default for every patch to production:**

1. Patch to `staging`, `shorebird preview` on a real phone (as above).
2. Promote with `--rollout 10`.
3. Wait a day (or until enough sessions arrive). Check `shorebird metrics adoption` to see the
   patch is actually reaching devices, and Crashlytics for new crashes (see *Watching* below).
4. Quiet → `--percentage 50`, wait again → `--percentage 100`.
5. New crashes → `patches rollback`. Unsure → leave the percentage alone; devices outside the
   rollout keep the newest patch that's at 100%.

**Watching:** a patched and an unpatched device report the same app version, so Crashlytics alone
can't tell them apart. Best: set a Crashlytics custom key with the running patch number from
`ShorebirdUpdater().readCurrentPatch()` (package `shorebird_code_push`) at start-up, then filter
crashes by it. That package is a new dependency — ask first (`CLAUDE.md` rule 12) and ship it in a
store release so it's in place before the patches you want to watch. Without it, compare the
release version's crash-free rate before and after the rollout started.

Rules:

- The percentage only goes **up**; to undo, roll back. Devices that already have the patch keep it.
- Roll back means: devices drop the patch on their next check and fall back to the newest patch
  that isn't rolled back, or to the base release. It applies on every track.
- Each platform has its own rollout, even when one `shorebird patch` built both. `shorebird patch`
  prints a rollout command per platform; check every platform is raised.
- Promote from the CLI with `--rollout`: the Console's "Change track" puts a patch at 100%.
- Finish every rollout (100% or rolled back) before the next patch: a newer patch at 100% silently
  stops the older rollout from reaching anyone, so its result is never learned.
- Skip the slow ramp only when the patch fixes something already broken for everyone (a crash,
  a login failure) — then the risk is in waiting, so go straight to 100%.
- Needs Shorebird CLI 1.6.139+. Devices on releases built with Flutter older than 3.35.7 get the
  patch only at 100%. Adoption numbers may read 0% for releases built with Flutter older than
  3.47.4. Percentages are set from the CLI or API, not the Console.
- With flavors: `--flavor` is documented for release, patch, preview and rollback. If `patches
  rollout` or `metrics adoption` asks which app, pass `--app-id` with the flavor's id from
  `shorebird.yaml` (see `--help`).

## Part 3 — Release builds

- Version `x.y.z+build` in `pubspec.yaml`; bump for every store release (build number always grows).
- Tester APK (not patchable): `flutter build apk --flavor <f> -t lib/main_<f>.dart --release`
  → `build/app/outputs/flutter-apk/app-<f>-release.apk`.
- Android signing from a git-ignored `key.properties`; iOS from Xcode profiles.
- iOS: after every release build, upload **all** dSYMs from the archive to the flavor's
  Crashlytics app (see `ios-native`), or crash reports show "Missing dSYM".
- Checklist: analyze + tests + static checks clean → version bumped → dart-defines correct →
  `shorebird release` per platform → upload → tag `release/<flavor>/<version>` → check on a real
  phone (both themes, all languages, cold start, notification tap).
- Patch checklist: same flags as its release → `staging` + preview → promote at 10% → crash
  reports quiet → 50% → 100% (or rolled back).

---

Author: Ritik Patle · Copyright © 2026 Ritik Patle · Free to use under the [MIT License](../../../LICENSE).
