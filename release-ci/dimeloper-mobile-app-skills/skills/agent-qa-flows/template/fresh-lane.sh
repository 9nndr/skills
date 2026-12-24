#!/usr/bin/env bash
# Clear the app on an Android emulator and open it, so a QA flow starts from a known state.
# Usage: fresh-lane.sh <emulator serial> <evidence folder>
#
# BUILD=staging (default): the installed app must contain STAGING_MARKER and must not
#   contain PRODUCTION_MARKER.
# BUILD=dev: the installed app must be debuggable. Its code comes from a dev server on
#   DEV_PORT, so the two markers are checked in the bundle that server sends (DEV_BUNDLE_URL).
# REVERSE_PORTS: ports on this computer that the app reaches as localhost, such as a local
#   backend: "54321 9000". DEV_PORT is added by itself.
# OPEN_URL: deep link to open instead of the launcher, e.g. a dev client's URL.
# SETUP_FLOW: optional Maestro flow that brings the app to the flow's starting point, such as
#   closing a developer menu, signing in or adding a record. It runs after the app was
#   opened, so it must not use launchApp. If it signs in, set QA_EMAIL and QA_PASSWORD_FILE.
#   The flow reads them as ${MAESTRO_QA_EMAIL} and ${MAESTRO_QA_PASSWORD}.
#
# The phone's setup. Every run sets all four, so nothing is left over from the run before:
# FONT_SCALE: text size, 1.0 (default) to 2.0.   THEME: light (default) or dark.
# SCREEN: size and density, e.g. "720x1280 320" for a small phone. Default: the emulator's own.
# APP_LANGUAGE: language of this app only, e.g. de-DE. Needs Android 13. Default: the phone's.
set -euo pipefail

APP="${APP:-com.example.myapp}"
BUILD="${BUILD:-staging}"
BUNDLE="${BUNDLE:-assets/index.android.bundle}" # React Native. Flutter: lib/arm64-v8a/libapp.so
STAGING_MARKER="${STAGING_MARKER:-https://api.staging.example.com}"
PRODUCTION_MARKER="${PRODUCTION_MARKER:-https://api.example.com}"
DEV_PORT="${DEV_PORT:-8081}"
# React Native with Metro. The entry differs per project, see the URL in Metro's output.
DEV_BUNDLE_URL="${DEV_BUNDLE_URL:-http://localhost:$DEV_PORT/index.bundle?platform=android&dev=true}"
REVERSE_PORTS="${REVERSE_PORTS:-}"
OPEN_URL="${OPEN_URL:-}"
SETUP_FLOW="${SETUP_FLOW:-}"
FONT_SCALE="${FONT_SCALE:-1.0}"
THEME="${THEME:-light}"
SCREEN="${SCREEN:-}"
APP_LANGUAGE="${APP_LANGUAGE:-}"
MAESTRO="${MAESTRO_BIN:-maestro}"
ADB="${ADB:-$(command -v adb || echo "${ANDROID_HOME:-}/platform-tools/adb")}"

SERIAL="${1:?Give the emulator serial, see: adb devices}"
EVIDENCE="${2:?Give the evidence folder}"
device() { "$ADB" -s "$SERIAL" "$@"; }
refuse() { echo "Refusing: $*" >&2; exit 1; }

# 1. Only emulators. The serial is checked first, then the device itself.
case "$SERIAL" in
  emulator-*) ;;
  *) refuse "$SERIAL is not an emulator, and this erases app data." ;;
esac
[ "$(device shell getprop ro.boot.qemu | tr -d '\r')" = 1 ] ||
  refuse "$SERIAL does not report itself as an emulator."

# 2. Only test builds.
APK="$(device shell pm path "$APP" | tr -d '\r' | sed -n 's/^package://p' | grep '/base\.apk$' || true)"
[ -n "$APK" ] || refuse "$APP is not installed on $SERIAL."
WORK="$(mktemp -d)"
trap 'rm -rf "$WORK"' EXIT
case "$BUILD" in
  staging)
    device pull "$APK" "$WORK/base.apk" >/dev/null 2>&1 || refuse "could not read the installed app."
    unzip -p "$WORK/base.apk" "$BUNDLE" >"$WORK/bundle" 2>/dev/null ||
      refuse "$BUNDLE is not in the installed app."
    ;;
  dev)
    device shell dumpsys package "$APP" >"$WORK/package"
    grep -qE '^ *(pkgF|f)lags=\[.* DEBUGGABLE ' "$WORK/package" || refuse "the installed app is not a debuggable build."
    nc -z localhost "$DEV_PORT" 2>/dev/null || refuse "no dev server is listening on port $DEV_PORT."
    curl -sf "$DEV_BUNDLE_URL" -o "$WORK/bundle" || refuse "could not read $DEV_BUNDLE_URL."
    ;;
  *) refuse "BUILD is '$BUILD', use staging or dev." ;;
esac
grep -qaF -- "$STAGING_MARKER" "$WORK/bundle" || refuse "the app does not name the test server."
if grep -qaF -- "$PRODUCTION_MARKER" "$WORK/bundle"; then
  refuse "the app names the production server."
fi

# 3. Set up the phone, clear the app, open it and run the setup flow.
[[ "$FONT_SCALE" =~ ^[0-9](\.[0-9]+)?$ ]] || refuse "FONT_SCALE is '$FONT_SCALE', use a number such as 1.3."
case "$THEME" in
  light) NIGHT=no ;;
  dark) NIGHT=yes ;;
  *) refuse "THEME is '$THEME', use light or dark." ;;
esac
[[ -z "$SCREEN" || "$SCREEN" =~ ^[0-9]+x[0-9]+\ [0-9]+$ ]] || refuse "SCREEN is '$SCREEN', use e.g. '720x1280 320'."
[[ "$APP_LANGUAGE" =~ ^[A-Za-z0-9-]*$ ]] || refuse "APP_LANGUAGE is '$APP_LANGUAGE', use e.g. de-DE."
SDK="$(device shell getprop ro.build.version.sdk | tr -d '\r')"
[ -z "$APP_LANGUAGE" ] || [ "$SDK" -ge 33 ] || refuse "APP_LANGUAGE needs Android 13 (API 33), this is API $SDK."
if [ -n "$SETUP_FLOW" ]; then
  [ -f "$SETUP_FLOW" ] || refuse "there is no setup flow at $SETUP_FLOW."
fi
if [ -n "$SETUP_FLOW" ] && grep -q MAESTRO_QA_ "$SETUP_FLOW"; then
  MAESTRO_QA_EMAIL="${QA_EMAIL:?Set QA_EMAIL}"
  MAESTRO_QA_PASSWORD="$(head -1 "${QA_PASSWORD_FILE:?Set QA_PASSWORD_FILE}")"
  [ -n "$MAESTRO_QA_PASSWORD" ] || refuse "QA_PASSWORD_FILE is empty."
  export MAESTRO_QA_EMAIL MAESTRO_QA_PASSWORD
fi
clear_app() { device shell pm clear "$APP" | grep -q Success || refuse "could not clear $APP."; }
clear_app
device shell settings put system font_scale "$FONT_SCALE"
device shell cmd uimode night "$NIGHT" >/dev/null
if [ -n "$SCREEN" ]; then
  device shell wm size "${SCREEN% *}"
  device shell wm density "${SCREEN#* }"
else
  device shell wm size reset
  device shell wm density reset
fi
if [ "$SDK" -ge 33 ]; then
  device shell "cmd locale set-app-locales '$APP' --locales '$APP_LANGUAGE'"
fi
device logcat -b crash -c # A crash log in the evidence is from this run.
[ "$BUILD" = dev ] && REVERSE_PORTS="$DEV_PORT $REVERSE_PORTS"
for port in $REVERSE_PORTS; do device reverse "tcp:$port" "tcp:$port" >/dev/null; done
if [ -n "$OPEN_URL" ]; then
  START="am start -W -a android.intent.action.VIEW -d '$OPEN_URL' $APP"
else
  ACTIVITY="$(device shell cmd package resolve-activity --brief -c android.intent.category.LAUNCHER "$APP" | tr -d '\r' | tail -1)"
  START="am start -W -n '$ACTIVITY'"
fi
# am start can report an error and still exit 0, so read what it says as well.
if ! device shell "$START" >"$WORK/start" 2>&1 || grep -q '^Error' "$WORK/start"; then
  echo "The app was cleared but did not open:" >&2
  cat "$WORK/start" >&2
  exit 1
fi
if [ -n "$SETUP_FLOW" ]; then
  # Maestro writes typed text, the password included, into its debug output. That goes to
  # the folder deleted on exit.
  if ! "$MAESTRO" --device "$SERIAL" test --debug-output "$WORK/maestro" --flatten-debug-output \
    "$SETUP_FLOW" >"$WORK/setup.log" 2>&1; then
    clear_app # The failed screen can show the password.
    echo "The setup flow failed. Run it by hand to see why, with a throwaway password if it signs in." >&2
    exit 1
  fi
fi

# 4. Give the tester commands that reach this emulator only.
mkdir -p "$EVIDENCE"
EVIDENCE="$(cd "$EVIDENCE" && pwd)"
printf '#!/bin/sh\nexec "%s" -s "%s" "$@"\n' "$ADB" "$SERIAL" >"$EVIDENCE/device"
printf '#!/bin/sh\n"%s" -s "%s" shell am force-stop "%s"\nexec "%s" -s "%s" shell "%s"\n' \
  "$ADB" "$SERIAL" "$APP" "$ADB" "$SERIAL" "$START" >"$EVIDENCE/restart"
chmod +x "$EVIDENCE/device" "$EVIDENCE/restart"
echo "Phone: text $FONT_SCALE, $THEME, screen ${SCREEN:-default}, language ${APP_LANGUAGE:-default}"
echo "Ready: $APP on $SERIAL, commands: $EVIDENCE/device and $EVIDENCE/restart"
