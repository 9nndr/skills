#!/usr/bin/env bash
# Backs up or restores a debuggable app's private data (databases, shared_prefs, files, no_backup) on an EMULATOR.
#
#   bash app_data.sh backup  <serial> <package> <out.tar> [--user <id>]
#   bash app_data.sh restore <serial> <package> <in.tar>  [--user <id>]
#
# Uses `run-as`, so the installed build must be debuggable (a debug build; not a release build, even one signed with
# the debug key). Restore force-stops the app, deletes the restored folders, then unpacks the archive. Restore refuses
# serials that are not emulators: never overwrite data on a real phone.
set -euo pipefail
export MSYS_NO_PATHCONV=1   # keep /data/local/tmp from being rewritten by Git Bash

if [ $# -lt 4 ] || [ "$1" = "--help" ] || [ "$1" = "-h" ]; then sed -n '2,10p' "$0"; exit 0; fi
mode="$1"; serial="$2"; pkg="$3"; file="$4"; shift 4
user_args=""
if [ "${1:-}" = "--user" ]; then user_args="--user ${2:?--user needs an id}"; fi

if [ "$mode" = "restore" ]; then
  case "$serial" in emulator-*) ;; *) echo "refusing to restore on $serial: emulators only" >&2; exit 1 ;; esac
fi

here="$(cd "$(dirname "$0")" && pwd)"
eval "$(bash "$here/find_sdk.sh")"
adb() { "$ADB" -s "$serial" "$@"; }

if ! adb shell run-as "$pkg" $user_args true 2>/dev/null; then
  echo "run-as failed: $pkg is not installed, not debuggable, or the user id is wrong" >&2; exit 1
fi
dirs="databases shared_prefs files no_backup"

case "$mode" in
  backup)
    adb exec-out "run-as $pkg $user_args sh -c 'tar -cf - \$(ls -d $dirs 2>/dev/null)'" > "$file"
    [ -s "$file" ] || { echo "empty backup" >&2; exit 1; }
    echo "backup: $file ($(wc -c < "$file" | tr -d ' ') bytes)"
    tar --force-local -tf "$file" 2>/dev/null | head -20 || tar -tf "$file" | head -20
    ;;
  restore)
    [ -s "$file" ] || { echo "archive not found or empty: $file" >&2; exit 1; }
    tmp="/data/local/tmp/app_data_restore.tar"
    adb shell am force-stop "$pkg"
    adb push "$file" "$tmp" >/dev/null 2>&1 || { echo "adb push failed" >&2; exit 1; }
    adb shell "run-as $pkg $user_args sh -c 'rm -rf $dirs'"
    adb shell "cat $tmp | run-as $pkg $user_args tar -xf -"
    adb shell rm -f "$tmp"
    echo "restored into $pkg on $serial"
    ;;
  *) echo "mode must be backup or restore" >&2; exit 1 ;;
esac
