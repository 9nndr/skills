#!/usr/bin/env bash
# Clean status bar for store screenshots: fixed clock, full battery and signal, no notifications.
#   demo_mode.sh on   |   demo_mode.sh off
set -euo pipefail
b() { adb shell am broadcast -a com.android.systemui.demo -e command "$@" >/dev/null; }
case "${1:-on}" in
  on)
    adb shell settings put global sysui_demo_allowed 1
    b enter
    b clock -e hhmm 1930
    b battery -e level 100 -e plugged false
    b network -e wifi show -e level 4 -e fully true -e mobile hide   # fully: no "!" (no internet) badge
    b notifications -e visible false
    echo "demo mode on" ;;
  off)
    b exit
    echo "demo mode off" ;;
  *) echo "usage: $0 on|off" >&2; exit 2 ;;
esac
