# Emulator and phone testing over adb

Set up the tools once per shell: `eval "$(bash scripts/find_sdk.sh)"` exports `ANDROID_SDK`, `ADB`, `BUILD_TOOLS`
and `JAVA_HOME` when it finds them.

## Devices

```bash
"$ADB" devices -l                                  # serials: emulator-5554, a USB serial, or ip:port / mDNS name
"$EMULATOR" -list-avds
"$EMULATOR" -avd <name> -no-snapshot-save -no-boot-anim &     # -no-snapshot-save keeps the AVD clean
"$ADB" -s emulator-5554 wait-for-device
until [ "$("$ADB" -s emulator-5554 shell getprop sys.boot_completed | tr -d '\r')" = "1" ]; do sleep 3; done
"$ADB" -s emulator-5554 emu kill                   # shut it down when done
```

**Always pass `-s <serial>`**, also inside scripts. Keep one emulator **without** a Google account for date tricks and
destructive tests, and use a signed-in one only for sync tests.

## Install and launch

```bash
"$ADB" -s <serial> install -r app.apk              # keeps data; fails on signature mismatch (never uninstall to "fix" it)
"$ADB" -s <serial> install -r --user 0 app.apk     # phones with a second user (Samsung Secure Folder, work profile): main user only
"$ADB" -s <serial> shell pm list packages <package>
"$ADB" -s <serial> shell am start -W -n <package>/<activity>     # TotalTime in ms
"$ADB" -s <serial> shell monkey -p <package> -c android.intent.category.LAUNCHER 1 >/dev/null 2>&1   # launch without knowing the activity
"$ADB" -s <serial> shell am force-stop <package>
```

## Driving the UI by text

Compose exposes text and content descriptions to the accessibility tree, so `uiautomator dump` sees them.
`scripts/ui_drive.py` wraps this:

```bash
python scripts/ui_drive.py --serial emulator-5554 texts                         # list visible texts
python scripts/ui_drive.py --serial emulator-5554 tap "Continue without an account" --shot out/1.png
python scripts/ui_drive.py --serial emulator-5554 wait "Today's progress" --timeout 10
python scripts/ui_drive.py --serial emulator-5554 shot out/2.png
python scripts/ui_drive.py --serial emulator-5554 type "2.5" --into "Amount"   # tap the field, then type
python scripts/ui_drive.py --serial emulator-5554 scroll-to "Delete account"      # swipe until it is on screen
python scripts/ui_drive.py --serial emulator-5554 scroll down --times 2
python scripts/ui_drive.py --serial emulator-5554 key back                         # back, home, enter, tab, delete
python scripts/ui_drive.py --serial emulator-5554 crashes --package <package>  # FATAL / R8-style errors in logcat
python scripts/ui_drive.py --serial emulator-5554 clear-log                     # before a test run
```

- Matching is exact first, then prefix. If a label is missing (icons without content descriptions), tap by
  coordinates: `"$ADB" -s <serial> shell input tap <x> <y>` in **device pixels**. Screenshots shown scaled down need
  the scale factor applied.
- `type` sends ASCII through `input text` (the script escapes spaces and shell characters). `input text` cannot type
  anything else, so for Turkish letters, accents or emoji the script puts the text on the emulator's clipboard with a
  small helper (`scripts/clip/Clip.java`, compiled once with the SDK's javac and d8) and presses Paste. It refuses
  this on a real phone, where it would overwrite the user's clipboard.
- A "+" that opens a dialog is not a "+1": look at the screenshot after the first tap before repeating taps.
- **Look at every screenshot.** Reading the dump is not the same as seeing overlap, clipping or wrong colors.
- Wake and unlock first if the screen is off: `shell input keyevent KEYCODE_WAKEUP` and `shell wm dismiss-keyguard`.

## Logs

```bash
"$ADB" -s <serial> logcat -c                                     # clear before the run
"$ADB" -s <serial> logcat -d | grep -E "FATAL EXCEPTION|AndroidRuntime"
"$ADB" -s <serial> logcat -d --pid=$("$ADB" -s <serial> shell pidof <package>)   # only the app's lines
```

After R8 builds also search for `ClassNotFoundException`, `NoSuchMethodError`, `NoSuchFieldException`,
`Resources$NotFoundException` and serialization errors.

## Screenshots and video

```bash
MSYS_NO_PATHCONV=1 "$ADB" -s <serial> exec-out screencap -p > shot.png     # exec-out keeps PNG bytes intact
"$ADB" -s <serial> shell screenrecord --time-limit 15 /sdcard/rec.mp4 && "$ADB" -s <serial> pull /sdcard/rec.mp4
```

Animations: record a short video and extract frames (ffmpeg) to check them frame by frame; a single screenshot hides
glitches like an empty frame at a loop seam.

## App data on an emulator (debuggable builds only)

Before a destructive test or before installing a release build over a debug one, back up the private data, and
restore it afterwards. `scripts/app_data.sh` does this with `run-as` and `tar`:

```bash
bash scripts/app_data.sh backup  emulator-5554 <package> backup.tar
bash scripts/app_data.sh restore emulator-5554 <package> backup.tar     # force-stops the app first
```

Single files work too: `"$ADB" -s <serial> exec-out run-as <package> cat databases/app.db > app.db`. To seed test
data, pull the database, edit it with `sqlite3` or Python, push it back the same way, and delete `-wal` / `-shm`
files before reopening. On an emulator with several Android users, add `--user <id>` to `run-as`.

Rotate to landscape: `settings put system accelerometer_rotation 0` first, then `settings put system user_rotation 1`
(back: `user_rotation 0` and `accelerometer_rotation 1`). Without turning auto-rotate off first, `user_rotation` is
ignored. A screenshot of a rotated screen is 2400x1080 (or similar), so check the size before resizing it.

`screencap` takes about 0.4 s a frame, so an animation shorter than that (a 0.3 s fade, a spring) is over before the
first frame; you only see the end state. To check one, record with `screenrecord`, or compare the state before and
after. ffmpeg may not be installed on Windows; a contact sheet of frames made with Pillow works instead.

## Dates and time-dependent features

On an **accountless** emulator: turn on airplane mode (so nothing syncs and network time does not fight back), then
`"$ADB" -s <serial> shell cmd alarm set-time <epoch-ms>`. Step day by day to test streaks, weekly summaries or
"after N days" notifications. Changing the time triggers `TIME_SET`, so alarms are rescheduled, which is itself worth
testing. Never do this on a device with a synced account or on the user's phone.

Time cannot be sped up on an emulator with a Google Play image and a signed-in account: the shell is not root and
`cmd alarm set-time` is refused. A feature that depends on elapsed time (a 25-minute timer) is then tested by waiting.
Use the shortest setting the app allows (10 minutes), start a background capture loop with timestamps at the moments
that matter, and do other work while it runs. A debug-only time multiplier in the app is the alternative, but it puts
test code in the app.

## The user's phone

- Confirm the serial with `adb devices -l` (model name). USB serials and wireless `adb-...._adb-tls-connect._tcp`
  names both work with `-s`.
- Only `install -r` of an APK signed with the same key, after the user says yes. No uninstall, no `pm clear`, no
  settings or date changes, no file deletion.
- Some phones block USB installs by default (Samsung's Auto Blocker must be off); the user has to change it.
- Wireless debugging needs the phone and computer on the same network. If the user is away, send the APK file
  instead (see `release-build-and-r8.md` for a small debug APK) and give short instructions.
- Before saying "installed", check `pm list packages` and `dumpsys package <package> | grep versionName` on the
  phone, and ask the user to confirm what they see.
