# Screens for Tally's store listing. Sourced after adb_ui.sh, with $RAW set:
#   source <wnb-play-store-assets>/scripts/adb_ui.sh; RAW=…; source .claude/store-assets/capture.sh
# Names must match "raw" entries in captions.json. Expects the data from seed.py.

capture "$RAW" list                                              # games list, light theme

tap_by 'text="Rummy night"' 2.5;            capture "$RAW" scoreboard

tap_by 'content-desc="Sam: 255 points"' 2                         # a total opens the keypad
tap_by 'text="5"' 0.4; tap_by 'text="4"' 1; capture "$RAW" keypad # shows +54, not confirmed
adb shell input keyevent KEYCODE_BACK; sleep 1.5

tap_by 'text="Rounds"' 2;                   capture "$RAW" rounds
adb shell input keyevent KEYCODE_BACK; sleep 2

tap_by 'text="Yahtzee"' 2.5                                       # finish it on camera for the confetti
tap_by 'content-desc="More options"'
tap_by 'text="Finish game"'
tap_by 'text="Finish"' 1.1;                 capture "$RAW" results
adb shell input keyevent KEYCODE_BACK; sleep 1.5

adb shell "cmd uimode night yes"; sleep 2.5
tap_by 'text="Rummy night"' 2.5;            capture "$RAW" dark
adb shell "cmd uimode night no"
