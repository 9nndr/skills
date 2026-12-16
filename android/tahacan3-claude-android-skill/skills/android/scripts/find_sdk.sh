#!/usr/bin/env bash
# Finds the Android SDK, adb, emulator, the newest build-tools and a JDK, and prints them as shell exports.
#
#   eval "$(bash find_sdk.sh)"          # then use "$ADB", "$EMULATOR", "$BUILD_TOOLS", "$JAVA_HOME"
#   bash find_sdk.sh --project <dir>    # also read sdk.dir from <dir>/local.properties
#
# ADB_NATIVE is the adb path a native Windows program (e.g. Python) should use. It differs from ADB when the shell runs
# inside a packaged (MSIX) app whose %LOCALAPPDATA% is virtualized.
set -euo pipefail

project="."
if [ "${1:-}" = "--help" ] || [ "${1:-}" = "-h" ]; then sed -n '2,8p' "$0"; exit 0; fi
if [ "${1:-}" = "--project" ]; then project="${2:?--project needs a directory}"; fi

exe=""
case "$(uname -s 2>/dev/null || echo unknown)" in MINGW*|MSYS*|CYGWIN*) exe=".exe" ;; esac

candidates=()
[ -n "${ANDROID_HOME:-}" ] && candidates+=("$ANDROID_HOME")
[ -n "${ANDROID_SDK_ROOT:-}" ] && candidates+=("$ANDROID_SDK_ROOT")
if [ -f "$project/local.properties" ]; then
  # sdk.dir=C\:\\Users\\me\\AppData\\Local\\Android\\Sdk  ->  C:/Users/me/AppData/Local/Android/Sdk
  dir=$(sed -n 's/^sdk\.dir=//p' "$project/local.properties" | sed 's/\\:/:/g; s/\\\\/\//g' | tr -d '\r')
  if [ -n "$dir" ]; then
    command -v cygpath >/dev/null 2>&1 && dir=$(cygpath -u "$dir")
    candidates+=("$dir")
  fi
fi
candidates+=("$HOME/AppData/Local/Android/Sdk" "$HOME/Library/Android/sdk" "$HOME/Android/Sdk" "/opt/android-sdk")

sdk=""
for c in "${candidates[@]}"; do
  if [ -x "$c/platform-tools/adb$exe" ]; then sdk="$c"; break; fi
done
if [ -z "$sdk" ]; then echo "echo 'Android SDK not found; set ANDROID_HOME' >&2"; exit 1; fi

build_tools=""
if [ -d "$sdk/build-tools" ]; then
  # Numeric sort per field instead of `sort -V`, which older macOS sort lacks.
  newest=$(ls "$sdk/build-tools" | sort -t. -k1,1n -k2,2n -k3,3n | tail -1)
  [ -n "$newest" ] && build_tools="$sdk/build-tools/$newest"
fi

java_home="${JAVA_HOME:-}"
if [ -z "$java_home" ]; then
  for j in "/c/Program Files/Android/Android Studio/jbr" "/Applications/Android Studio.app/Contents/jbr/Contents/Home" \
           "$HOME/android-studio/jbr" "/opt/android-studio/jbr" "/snap/android-studio/current/jbr"; do
    if [ -x "$j/bin/java$exe" ]; then java_home="$j"; break; fi
  done
fi
if [ -z "$java_home" ] && [ -x /usr/libexec/java_home ]; then java_home=$(/usr/libexec/java_home 2>/dev/null || true); fi
if [ -z "$java_home" ] && command -v java >/dev/null 2>&1; then
  # A java on PATH (often a symlink): ask it where it lives.
  java_home=$(java -XshowSettings:properties -version 2>&1 | sed -n 's/^ *java\.home = //p' | tr -d '\r')
  [ -n "$java_home" ] && command -v cygpath >/dev/null 2>&1 && java_home=$(cygpath -u "$java_home")
fi

adb_native="$sdk/platform-tools/adb$exe"
if [ -n "$exe" ] && command -v cygpath >/dev/null 2>&1; then
  adb_native=$(cygpath -w "$adb_native")
  # Packaged apps: the shell's AppData may be a virtualized view of ...\Packages\<family>\LocalCache\Local.
  if [ -n "${LOCALAPPDATA:-}" ]; then
    for real in "$(cygpath -u "$LOCALAPPDATA")"/Packages/*/LocalCache/Local/Android/Sdk/platform-tools/adb.exe; do
      if [ -f "$real" ]; then adb_native=$(cygpath -w "$real"); break; fi
    done
  fi
fi

echo "export ANDROID_SDK=\"$sdk\""
echo "export ADB=\"$sdk/platform-tools/adb$exe\""
echo "export ADB_NATIVE='$adb_native'"
echo "export EMULATOR=\"$sdk/emulator/emulator$exe\""
[ -n "$build_tools" ] && echo "export BUILD_TOOLS=\"$build_tools\""
[ -n "$java_home" ] && echo "export JAVA_HOME=\"$java_home\""
exit 0
