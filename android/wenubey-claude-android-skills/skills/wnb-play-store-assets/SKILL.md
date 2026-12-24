---
name: wnb-play-store-assets
description: Regenerate an Android app's Google Play store screenshots from the running app — seed realistic demo data on an emulator, put the status bar in demo mode, capture each screen, frame them with captions on the brand background, check them against Play's size rules and place them in the Gradle Play Publisher listing folder. Use when the UI changed visibly, when the user asks for new or better store screenshots, or before a release that changes what users see. Also helps write the per-project seed and capture scripts the first time.
---

# Play Store assets

Generic tooling (in `scripts/` next to this file) plus three small **per-project** files:

| Project file (default path) | What it is |
|---|---|
| `.claude/store-assets/seed.py` | Fills a debug build on the emulator with realistic demo data (optional if the app needs none) |
| `.claude/store-assets/capture.sh` | The screens to capture: a sourced shell script that navigates with `tap_by` and calls `capture "$RAW" <name>` |
| `.claude/store-assets/captions.json` | Shot order, captions, font and brand colours for framing |

Paths can be overridden in `.claude/android-tooling.json` (`storeAssets.*`). The listing folder is
`play.listingDir` (default `<module>/src/main/play`); the application id comes from
`applicationId` or `<module>/build.gradle.kts`. `example/` next to this file holds a complete,
working set of the three files for a Room-based app (Tally) to copy from.

Keep raw captures in a scratch folder (`$RAW`), never in the repo. Restore every emulator setting
you change.

## 0. First time in a project: write the three files

1. Install a debug build on an emulator and walk the app with `ui_dump` (from `scripts/adb_ui.sh`)
   to learn each screen's labels. Pick 4–8 screens that sell the app; one dark-theme shot is a good
   last frame.
2. **seed.py** — only if screenshots need data. For a Room app, copy `example/seed.py`: it pulls the
   database with `run-as` (debug builds only), rewrites the tables with SQLite, and pushes it back.
   Change `PACKAGE`, the database name, and the `seed()` body to match the app's schema
   (`<module>/schemas/**/<version>.json` lists tables and columns). Use believable names and numbers.
   Apps on DataStore or files need a different approach (e.g. a debug-only seeding intent) — ask.
3. **capture.sh** — copy `example/capture.sh` and replace the steps. Prefer `content-desc` and exact
   `text="…"` patterns over coordinates so it survives layout changes.
4. **captions.json** — copy `example/captions.json`; set `font` (a TTF in the project), colours and
   one caption per shot: benefit first, at most two short lines, no jargon.

Show the user the shot list and captions before capturing.

## 1. Tools

- Emulator only — seeding replaces the app's data. With several devices, `export ANDROID_SERIAL=…`
  (`adb devices -l`). Prefer an emulator you started yourself over one the user is using.
- Pillow: `python3 -m venv "$SCRATCH/venv" && "$SCRATCH/venv/bin/pip" install -q pillow`.
- If text entry is needed and the soft keyboard eats `adb shell input text`, temporarily
  `adb shell ime disable <id>` (`adb shell ime list -s`) and re-enable it afterwards.

## 2. Install, seed, demo mode

```bash
./gradlew :<module>:installDebug
adb shell monkey -p <applicationId> -c android.intent.category.LAUNCHER 1   # first launch creates storage
python3 .claude/store-assets/seed.py                                         # if the project has one
<skill-dir>/scripts/demo_mode.sh on
adb shell am force-stop <applicationId>; adb shell monkey -p <applicationId> -c android.intent.category.LAUNCHER 1
```

## 3. Capture

```bash
source <skill-dir>/scripts/adb_ui.sh     # ui_dump, tap_by, hold_by, capture (bash and zsh)
RAW="$SCRATCH/raw"
source .claude/store-assets/capture.sh    # uses $RAW
```

When a `tap_by` misses, run `ui_dump` to see the screen. **Look at every raw PNG** before framing:
wrong screen, a system dialog ("System UI isn't responding"), a keyboard or debug data → recapture.
Animations only run when `animator_duration_scale` is not `0`.

## 4. Frame and place

```bash
"$SCRATCH/venv/bin/python" <skill-dir>/scripts/frame_screenshots.py \
  --raw "$RAW" --captions .claude/store-assets/captions.json \
  --out <listingDir>/listings/<lang>/graphics/phone-screenshots
```

Files are written as `1.png … N.png` in the order of `captions.json`. Delete stale higher-numbered
files if the new set is shorter.

## 5. Check against Play's rules

- 2–8 phone screenshots; each side 320–3840 px; long side ≤ 2 × short side (1080×1920 passes); ≤ 8 MB.
- They must show the actual app. If the way images are produced changed, remind the user to
  re-check the AI asset declaration in Play Console.

Make a contact sheet and look at it. Clean up: `demo_mode.sh off`, re-enable keyboards, return the
emulator to how you found it.

## 6. Publish (only with the user's go-ahead)

Images reach Play only when published. Commit them; then, after the user confirms (it changes the
live store page):

```bash
ANDROID_PUBLISHER_CREDENTIALS="$(cat <service-account.json>)" ./gradlew :<module>:publishReleaseListing
```
